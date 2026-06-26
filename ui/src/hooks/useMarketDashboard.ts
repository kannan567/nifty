import { useQuery } from "@tanstack/react-query";
import { fetchDashboard } from "../api/market";

export function useMarketDashboard() {
  return useQuery({
    queryKey: ["nifty-dashboard"],
    queryFn: fetchDashboard,
    refetchInterval: 60_000,
    staleTime: 30_000,
  });
}
