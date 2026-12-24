export interface SSEEvent {
  event: string;
  data: string;
}

/**
 * Incremental Server-Sent Events parser for fetch() POST streams.
 * Properly handles partial frames across chunk boundaries and multi-line `data:` fields.
 */
export class SSEParser {
  private buffer = "";

  push(chunk: string): SSEEvent[] {
    this.buffer += chunk.replace(/\r\n/g, "\n");
    const events: SSEEvent[] = [];

    let delimiterIndex = this.buffer.indexOf("\n\n");
    while (delimiterIndex !== -1) {
      const rawBlock = this.buffer.slice(0, delimiterIndex);
      this.buffer = this.buffer.slice(delimiterIndex + 2);
      const parsed = this.parseBlock(rawBlock);
      if (parsed) {
        events.push(parsed);
      }
      delimiterIndex = this.buffer.indexOf("\n\n");
    }
    return events;
  }

  flush(): SSEEvent[] {
    const trimmed = this.buffer.trim();
    this.buffer = "";
    if (!trimmed) return [];
    const parsed = this.parseBlock(trimmed);
    return parsed ? [parsed] : [];
  }

  private parseBlock(block: string): SSEEvent | null {
    const lines = block.split("\n");
    let event = "message";
    const dataLines: string[] = [];

    for (const line of lines) {
      if (!line || line.startsWith(":")) continue;
      if (line.startsWith("event:")) {
        event = line.slice(6).trim();
      } else if (line.startsWith("data:")) {
        dataLines.push(line.slice(5).trimStart());
      }
    }

    if (dataLines.length === 0) return null;
    return { event, data: dataLines.join("\n") };
  }
}
