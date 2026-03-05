mod server;
mod os_driver;
mod smoothing;

use std::sync::Arc;
use os_driver::OSDriver;
use tracing::Level;

#[tokio::main]
async fn main() {
    // Initialize high-performance logging
    tracing_subscriber::fmt()
        .with_max_level(Level::INFO)
        .init();

    let driver = Arc::new(OSDriver::new());
    
    // Bind strictly to localhost (127.0.0.1) for maximum security.
    // This ensures outside networks cannot hijack the user's mouse.
    server::start_server("127.0.0.1:9999", driver).await;
}