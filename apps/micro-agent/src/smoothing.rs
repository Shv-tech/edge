pub struct MotionSmoother {
    last_x: f64,
    last_y: f64,
    alpha: f64, // Smoothing factor (0.0 to 1.0)
}

impl MotionSmoother {
    pub fn new(alpha: f64) -> Self {
        Self {
            last_x: 0.0,
            last_y: 0.0,
            alpha,
        }
    }

    pub fn smooth(&mut self, target_x: i32, target_y: i32) -> (i32, i32) {
        if self.last_x == 0.0 && self.last_y == 0.0 {
            // First frame initialization
            self.last_x = target_x as f64;
            self.last_y = target_y as f64;
            return (target_x, target_y);
        }

        // Apply smoothing algorithm
        self.last_x = self.alpha * (target_x as f64) + (1.0 - self.alpha) * self.last_x;
        self.last_y = self.alpha * (target_y as f64) + (1.0 - self.alpha) * self.last_y;

        (self.last_x.round() as i32, self.last_y.round() as i32)
    }
}