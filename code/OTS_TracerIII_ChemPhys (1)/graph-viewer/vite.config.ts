import { defineConfig } from "vite";
import { resolve } from "node:path";

export default defineConfig({
  root: ".",
  publicDir: "public",
  server: {
    port: 5179,
    fs: { allow: [".."] },
  },
  resolve: {
    alias: {
      "@data": resolve(__dirname, "../data/graph"),
    },
  },
});
