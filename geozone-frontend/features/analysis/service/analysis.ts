import { AnalysisResponse } from "../types/type";
import { consumeSSE } from "@/features/analysis/service/sse";
import { GenerateAnalysisParams } from "../types/type";

import { api } from "@/api/apiClient";

export const AnalysisService = {
  generateParcelAnalysis: async ({
    parcelId,
    signal,
  }: GenerateAnalysisParams) => {
    const response = await api.post(
      "/analysis/parcels",
      { parcelId: parcelId },
      { withCredentials: true },
    );

    // if (!response) {
    //   if (response.status === 404) {
    //     throw new Error("No zoning data found for this parcel.");
    //   }

    //   if (response.status === 429) {
    //     throw new Error("Too many requests. Please try again later.");
    //   }

    //   throw new Error("Unable to generate parcel analysis.");
    // }

    let result: AnalysisResponse | undefined;

    await consumeSSE(
      response,
      ({ event, data }) => {
        if (event === "result") {
          result = data as AnalysisResponse;
        }

        if (event === "error") {
          const message = (data as { message?: string }).message;
          throw new Error(message ?? "Analysis generation failed.");
        }
      },
      signal,
    );

    if (!result) {
      throw new Error("The analysis stream ended without a result.");
    }

    return result;
  },
};
