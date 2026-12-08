import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";

/*
 * Vite — serveur de developpement.
 *
 * LE PROXY EST LA SEULE ADRESSE DU BACKEND.
 *
 * L'interface n'ecrit plus "http://127.0.0.1:8000" dans chaque
 * appel : elle demande /api/... et Vite transmet au backend. Le
 * port du backend n'existe donc qu'ici.
 *
 * LA SURVEILLANCE EXCLUT LE DOSSIER RUST.
 *
 * Sans cela, Vite surveille src-tauri/target, ou Rust ecrit des
 * centaines de fichiers temporaires pendant la compilation. Sur
 * Windows, il verrouille la DLL en cours d'ecriture, et le
 * guetteur echoue :
 *
 *     file watcher error: EBUSY: resource busy or locked
 *
 * Rien de tout cela n'est du code source : on ne surveille que
 * ce qui se modifie a la main.
 */

export default defineConfig({
  plugins: [
    react(),
    tailwindcss(),
  ],

  server: {
    port: 5173,
    strictPort: true,

    proxy: {
      "/api": {
        target: "http://127.0.0.1:8000",
        changeOrigin: true,
        rewrite: (path) =>
          path.replace(/^\/api/, ""),
      },
    },

    watch: {
      ignored: [
        "**/src-tauri/target/**",
        "**/src-tauri/gen/**",
        "**/target/**",
        "**/.git/**",
        "**/node_modules/**",
        "**/dist/**",
      ],
    },
  },
});
