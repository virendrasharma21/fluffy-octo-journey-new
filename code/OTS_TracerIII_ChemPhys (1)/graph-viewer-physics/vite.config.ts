import { defineConfig } from "vite";
import { resolve } from "node:path";

// Physics graph viewer (parallel twin of graph-viewer). Runs on its own port so it
// can serve alongside the other viewer. publicDir holds the physics-named exports.
export default defineConfig({
  root: ".",
  publicDir: "public",
  server: {
    port: 5180,
    fs: { allow: [".."] },
  },
  preview: {
    port: 5180,
  },
  resolve: {
    alias: {
      "@data": resolve(__dirname, "../data/graph"),
    },
  },
});
