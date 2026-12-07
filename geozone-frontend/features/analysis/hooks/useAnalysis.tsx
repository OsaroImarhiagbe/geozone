import { useMutation } from "@tanstack/react-query";

import { AnalysisService } from "../service/analysis";

type GenerateVariables = {
  parcelId: string;
  signal: AbortSignal;
};

export function useParcelAnalysis() {
  return useMutation({
    mutationKey: ["parcel-analysis"],
    mutationFn: async ({ parcelId, signal }: GenerateVariables) => {
      const response = await AnalysisService.generateParcelAnalysis({
        parcelId,
        signal,
      });

      return response;
    },
  });
}
