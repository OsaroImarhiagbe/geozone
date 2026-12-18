"use client";
import { useMutation } from "@tanstack/react-query";
import { AnalysisService } from "../service/analysis";
import { AnalysisResponse } from "../types/type";
import { toast } from "sonner";
type GenerateVariables = {
  parcel_id: string;
  signal: AbortSignal;
};

export function useParcelAnalysis(onPartial: (p: AnalysisResponse) => void) {
  return useMutation({
    mutationKey: ["parcel-analysis"],
    mutationFn: async ({ parcel_id, signal }: GenerateVariables) => {
      const response = await AnalysisService.generateParcelAnalysis({
        parcel_id,
        signal,
        onPartial,
      });

      return response;
    },
    onError: (error) => {
      toast.error("Error Grabbing Analysis try again later", {
        position: "top-right",
      });
      console.error(`Error Getting Analysis: ${error}`);
    },
    retry: false, //avoid paying for duplicate generations
  });
}
