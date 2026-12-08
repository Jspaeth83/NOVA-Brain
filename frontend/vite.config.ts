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
 * POURQUOI CA COMPTE : dans un onglet de navigateur, appeler
 * directement 127.0.0.1:8000 expose a deux pieges — le port peut
 * changer, et un backend arrete laisse les requetes en attente
 * indefiniment. En passant par le proxy, Vite repond toujours a
 * l'interface, et une erreur devient une erreur visible.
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
  },
});
