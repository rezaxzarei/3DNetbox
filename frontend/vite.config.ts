import { defineConfig } from "vite";
import path from "node:path";

export default defineConfig({
  build: {
    outDir: path.resolve(__dirname, "../netbox_3dnetbox/static/netbox_3dnetbox/dist"),
    emptyOutDir: true,
    sourcemap: false,
    lib: {
      entry: path.resolve(__dirname, "src/main.ts"),
      name: "NetBox3DNetbox",
      formats: ["es"],
      fileName: () => "netbox-3dnetbox.js",
    },
    rollupOptions: {
      output: {
        inlineDynamicImports: true,
      },
    },
  },
});
