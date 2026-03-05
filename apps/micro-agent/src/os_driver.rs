use enigo::{Enigo, MouseControllable, MouseButton};
use std::sync::Arc;
use tokio::sync::Mutex;
use crate::smoothing::MotionSmoother;

pub struct OSDriver {
    enigo: Arc<Mutex<Enigo>>,
    smoother: Arc<Mutex<MotionSmoother>>,
}

impl OSDriver {
    pub fn new() -> Self {
        Self {
            enigo: Arc::new(Mutex::new(Enigo::new())),
            smoother: Arc::new(Mutex::new(MotionSmoother::new(0.6))), // 0.6 balances speed and smoothness
        }
    }

    pub async fn move_mouse(&self, x: i32, y: i32) {
        let mut smoother = self.smoother.lock().await;
        let (smooth_x, smooth_y) = smoother.smooth(x, y);
        
        let mut enigo = self.enigo.lock().await;
        enigo.mouse_move_to(smooth_x, smooth_y);
    }

    pub async fn click(&self) {
        let mut enigo = self.enigo.lock().await;
        enigo.mouse_click(MouseButton::Left);
    }
    
    pub async fn double_click(&self) {
        let mut enigo = self.enigo.lock().await;
        enigo.mouse_click(MouseButton::Left);
        enigo.mouse_click(MouseButton::Left);
    }
}