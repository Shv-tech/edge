/**
 * Core IPC Payload mapped to the Rust Daemon
 * Coordinates (x, y) must be normalized between 0.0 and 1.0.
 */
export type OSCommand = 
  | { action: 'Move'; x: number; y: number }
  | { action: 'Click' }
  | { action: 'DoubleClick' }
  | { action: 'Ping' };

export interface TelemetryPayload {
  userId: string;
  hardwareProfile: string;
  avgInferenceTimeMs: number;
  fps: number;
  timestamp: string;
}