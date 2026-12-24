"use client";
import { useMutation } from "@tanstack/react-query";
import { AnalysisService } from "../service/analysis";
import { AnalysisResponse } from "../types/type";
import { toast } from "sonner";
import { AxiosError } from "axios";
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
    onError: (error: AxiosError) => {
      if (error.response?.status == 401) {
        toast.error("You need to be logged in to use Munora AI bot.", {
          position: "top-right",
        });
      }
      if (error.response?.status === 500) {
        toast.error("Error Grabbing Analysis Try Again Later", {
          position: "top-right",
        });
      }
      if (error) {
        toast.error("Error", {
          position: "top-right",
        });
      }
      console.error(
        `Error Getting Analysis: ${error.message} and status: ${error.response?.status}`,
      );
    },
    retry: false, //avoid paying for duplicate generations
  });
}
