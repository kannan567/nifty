import axios from "axios";
import type { DashboardData } from "../types";

const client = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL ?? "",
  timeout: 30000,
});

export async function fetchDashboard(): Promise<DashboardData> {
  const { data } = await client.get<DashboardData>("/api/dashboard");
  return data;
}
