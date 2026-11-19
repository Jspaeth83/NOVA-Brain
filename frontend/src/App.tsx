function App() {
  return (
    <div
      style={{
        minHeight: "100vh",
        background: "#f4f4f5",
        padding: "32px",
        fontFamily: "Inter, sans-serif",
      }}
    >
      <div style={{ maxWidth: 1400, margin: "0 auto" }}>
        <h1
          style={{
            fontSize: "42px",
            fontWeight: 800,
            color: "#18181b",
          }}
        >
          NOVA Brain
        </h1>

        <p
          style={{
            color: "#71717a",
            marginTop: "8px",
          }}
        >
          Centre de décision commercial
        </p>

        <div
          style={{
            display: "grid",
            gridTemplateColumns:
              "repeat(4, minmax(0, 1fr))",
            gap: "16px",
            marginTop: "32px",
          }}
        >
          <Card
            title="CA Total"
            value="242 791 €"
          />

          <Card
            title="Commissions"
            value="17 346 €"
          />

          <Card
            title="Clients"
            value="36"
          />

          <Card
            title="Fournisseurs"
            value="17"
          />
        </div>

        <div
          style={{
            background: "white",
            padding: "24px",
            borderRadius: "24px",
            marginTop: "32px",
            borderLeft:
              "8px solid #f59e0b",
          }}
        >
          <h2>🔥 Priorité n°1</h2>

          <h3>
            CARREFOUR WITTENHEIM
          </h3>

          <p>
            52 jours sans commande
          </p>

          <p>
            Impact estimé : 1 427 €
          </p>
        </div>
      </div>
    </div>
  );
}

function Card({
  title,
  value,
}: {
  title: string;
  value: string;
}) {
  return (
    <div
      style={{
        background: "white",
        borderRadius: "20px",
        padding: "20px",
      }}
    >
      <p>{title}</p>

      <h2
        style={{
          fontSize: "32px",
          fontWeight: 700,
        }}
      >
        {value}
      </h2>
    </div>
  );
}

export default App;