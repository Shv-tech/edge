use std::net::SocketAddr;
use tokio::net::{TcpListener, TcpStream};
use tokio_tungstenite::accept_async;
use futures_util::StreamExt;
use serde::Deserialize;
use tracing::{info, error, warn};
use std::sync::Arc;
use crate::os_driver::OSDriver;

#[derive(Deserialize, Debug)]
#[serde(tag = "action")]
pub enum AgentCommand {
    Move { x: i32, y: i32 },
    Click,
    DoubleClick,
    Ping,
}

pub async fn start_server(addr: &str, driver: Arc<OSDriver>) {
    let listener = TcpListener::bind(&addr).await.expect("Failed to bind to local port");
    info!("🚀 Micro-Agent actively listening on: ws://{}", addr);

    while let Ok((stream, _)) = listener.accept().await {
        let driver_clone = driver.clone();
        // Spawn a new lightweight task for every connection
        tokio::spawn(handle_connection(stream, driver_clone));
    }
}

async fn handle_connection(stream: TcpStream, driver: Arc<OSDriver>) {
    let ws_stream = match accept_async(stream).await {
        Ok(ws) => ws,
        Err(e) => {
            error!("WebSocket handshake failed: {}", e);
            return;
        }
    };

    info!("Client connected successfully.");
    let (_, mut read) = ws_stream.split();

    while let Some(message) = read.next().await {
        if let Ok(msg) = message {
            if msg.is_text() {
                if let Ok(command) = serde_json::from_str::<AgentCommand>(msg.to_text().unwrap()) {
                    match command {
                        AgentCommand::Move { x, y } => driver.move_mouse(x, y).await,
                        AgentCommand::Click => driver.click().await,
                        AgentCommand::DoubleClick => driver.double_click().await,
                        AgentCommand::Ping => {}, 
                    }
                } else {
                    warn!("Received malformed JSON payload.");
                }
            }
        }
    }
    info!("Client disconnected.");
}