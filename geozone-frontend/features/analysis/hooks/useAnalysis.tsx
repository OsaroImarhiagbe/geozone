import { useMutation } from "@tanstack/react-query";

import { AnalysisService } from "../service/analysis";
import { AnalysisResponse } from "../types/type";

type GenerateVariables = {
  parcelId: string;
  signal: AbortSignal;
};

export function useParcelAnalysis(onPartial: (p: AnalysisResponse) => void) {
  return useMutation({
    mutationKey: ["parcel-analysis"],
    mutationFn: async ({ parcelId, signal }: GenerateVariables) => {
      const response = await AnalysisService.generateParcelAnalysis({
        parcelId,
        signal,
        onPartial,
      });

      return response;
    },
    retry: false, //avoid paying for duplicate generations
  });
}
