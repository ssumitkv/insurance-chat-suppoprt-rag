import { describe, expect, it } from "vitest";

import { SSEParser } from "@/lib/sse-parser";
import { validatePdfFile } from "@/lib/validation";

describe("SSEParser", () => {
  it("parses events split across partial network chunks", () => {
    const parser = new SSEParser();
    expect(parser.push('event: status\ndata: {"stage":"RETRIE')).toEqual([]);
    const events = parser.push('VING"}\n\nevent: token\ndata: {"text":"Hello "}\n\n');
    expect(events).toEqual([
      { event: "status", data: '{"stage":"RETRIEVING"}' },
      { event: "token", data: '{"text":"Hello "}' },
    ]);
  });

  it("handles multiline data fields and CRLF line endings", () => {
    const parser = new SSEParser();
    const events = parser.push("event: token\r\ndata: line1\r\ndata: line2\r\n\r\n");
    expect(events).toEqual([{ event: "token", data: "line1\nline2" }]);
  });

  it("flushes trailing event without terminating double newline", () => {
    const parser = new SSEParser();
    parser.push('event: done\ndata: {"message_id":"123"}');
    expect(parser.flush()).toEqual([{ event: "done", data: '{"message_id":"123"}' }]);
  });
});

describe("validatePdfFile", () => {
  it("rejects null and non-pdf files", () => {
    expect(validatePdfFile(null)).toBe("Please select a PDF file");
    const txt = new File(["hello"], "notes.txt", { type: "text/plain" });
    expect(validatePdfFile(txt)).toBe("Only PDF files (.pdf) are allowed");
  });

  it("rejects empty pdf files", () => {
    const empty = new File([], "empty.pdf", { type: "application/pdf" });
    expect(validatePdfFile(empty)).toBe("File is empty");
  });

  it("accepts a valid non-empty pdf file", () => {
    const valid = new File(["%PDF-1.4 content"], "policy.pdf", { type: "application/pdf" });
    expect(validatePdfFile(valid)).toBeNull();
  });
});
