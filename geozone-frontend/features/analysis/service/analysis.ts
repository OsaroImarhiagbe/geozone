import { GenerateAnalysisParams } from "../types/type";
import { parse } from "partial-json";
import { apiClient } from "@/api/apiClient";
import axios from "axios";

export const AnalysisService = {
  generateParcelAnalysis: async ({
    parcel_id,
    signal,
    onPartial,
  }: GenerateAnalysisParams) => {
    const response = await axios.post<ReadableStream<BufferSource>>(
      "http://localhost:8000/api/v1/analysis/parcels",
      { parcel_id },
      {
        adapter: "fetch",
        responseType: "stream",
        withCredentials: true,
        signal,
        timeout: 0,
      },
    );
    const reader = response.data
      .pipeThrough(new TextDecoderStream())
      .getReader();
    let buffer = "",
      json = "";
    while (true) {
      const { value, done } = await reader.read();
      if (done) break;
      buffer += value;
      const lines = buffer.split("\n");
      buffer = lines.pop()!;

      for (const l of lines) {
        const event = JSON.parse(l);
        if (event.type === "error") throw new Error(event.message);
        if (event.type === "done") return event.data;
        json += event.text;
        if (json.trim()) onPartial(parse(json));
      }
    }
    throw new Error("Stream ended early");
  },
};
