export type SSEEvent = {
  event: string;
  data: unknown;
};

export async function consumeSSE(
  response: Response,
  onEvent: (event: SSEEvent) => void,
  signal?: AbortSignal,
) {
  if (!response.body) {
    throw new Error("The response does not contain a readable stream.");
  }

  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";

  function processFrame(frame: string) {
    let event = "message";
    const data: string[] = [];

    for (const line of frame.split("\n")) {
      if (!line || line.startsWith(":")) continue;

      if (line.startsWith("event:")) {
        event = line.slice(6).trim();
      }

      if (line.startsWith("data:")) {
        data.push(line.slice(5).trimStart());
      }
    }

    if (data.length === 0) return;

    onEvent({
      event,
      data: JSON.parse(data.join("\n")),
    });
  }

  try {
    while (true) {
      if (signal?.aborted) {
        throw new DOMException("Request aborted", "AbortError");
      }

      const { value, done } = await reader.read();

      if (done) break;

      buffer += decoder.decode(value, { stream: true });
      buffer = buffer.replace(/\r\n/g, "\n");

      let boundary: number;

      while ((boundary = buffer.indexOf("\n\n")) !== -1) {
        const frame = buffer.slice(0, boundary);
        buffer = buffer.slice(boundary + 2);

        processFrame(frame);
      }
    }

    buffer += decoder.decode();

    if (buffer.trim()) {
      processFrame(buffer);
    }
  } finally {
    reader.releaseLock();
  }
}
