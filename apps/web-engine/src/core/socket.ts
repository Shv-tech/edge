export type OSCommand = 
  | { action: 'Move'; x: number; y: number } // x and y should be 0.0 to 1.0
  | { action: 'Click' }
  | { action: 'DoubleClick' }
  | { action: 'Ping' };

export class AgentSocket {
  private ws: WebSocket | null = null;
  private readonly url = 'ws://127.0.0.1:9999';
  public isConnected = false;

  constructor() {
    if (typeof window !== 'undefined') {
      this.connect();
    }
  }

  private connect() {
    this.ws = new WebSocket(this.url);

    this.ws.onopen = () => {
      this.isConnected = true;
      console.log('⚡ Connected to Local Rust Micro-Agent');
    };

    this.ws.onclose = () => {
      this.isConnected = false;
      console.warn('Disconnected from Micro-Agent. Retrying in 2s...');
      setTimeout(() => this.connect(), 2000);
    };

    this.ws.onerror = (err) => console.error('WebSocket Error:', err);
  }

  public dispatch(command: OSCommand) {
    if (this.isConnected && this.ws?.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify(command));
    }
  }
}

export const agentIPC = new AgentSocket();