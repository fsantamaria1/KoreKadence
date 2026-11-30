import http from "k6/http";
import { check } from "k6";

const BASE_URL = __ENV.BASE_URL || "http://localhost:8000";

export const options = {
  scenarios: {
    steady_250_rps: {
      executor: "constant-arrival-rate",
      rate: 250,          // requests per second
      timeUnit: "1s",
      duration: "1m",
      preAllocatedVUs: 50,
      maxVUs: 200,
    },
  },
  thresholds: {
    http_req_failed: ["rate==0"],      // no failed requests
    http_req_duration: ["p(95)<200"],  // 95% of requests finish in under 200 ms
  },
};

export default function () {
  const res = http.get(`${BASE_URL}/api/health/db`);
  check(res, { "status is 200": (r) => r.status === 200 });
}