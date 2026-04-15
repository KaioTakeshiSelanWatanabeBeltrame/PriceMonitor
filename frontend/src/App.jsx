import { useEffect, useMemo, useState } from "react";

import { api } from "./api";

const currencyFormatter = new Intl.NumberFormat("pt-BR", {
  style: "currency",
  currency: "BRL",
});

function formatDate(value) {
  try {
    return new Date(value).toLocaleString("pt-BR");
  } catch {
    return "-";
  }
}

function formatVariation(value) {
  const signal = value > 0 ? "+" : "";
  return `${signal}${value.toFixed(2)}%`;
}

function buildSparklinePoints(values, width = 640, height = 220, padding = 16) {
  if (values.length === 0) {
    return "";
  }

  if (values.length === 1) {
    const centerY = Math.round(height / 2);
    return `${padding},${centerY} ${width - padding},${centerY}`;
  }

  const min = Math.min(...values);
  const max = Math.max(...values);
  const range = max - min || 1;
  const usableWidth = width - padding * 2;
  const usableHeight = height - padding * 2;

  return values
    .map((value, index) => {
      const x = padding + (index / (values.length - 1)) * usableWidth;
      const y = padding + (1 - (value - min) / range) * usableHeight;
      return `${x.toFixed(1)},${y.toFixed(1)}`;
    })
    .join(" ");
}

export default function App() {
  const [products, setProducts] = useState([]);
  const [selectedProductId, setSelectedProductId] = useState(null);
  const [history, setHistory] = useState([]);
  const [form, setForm] = useState({ name: "", url: "" });
  const [alertThreshold, setAlertThreshold] = useState(() => {
    const fromStorage = Number(globalThis.localStorage?.getItem("pm-alert-threshold"));
    return Number.isFinite(fromStorage) && fromStorage > 0 ? fromStorage : 5;
  });
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState("");

  const selectedProduct = useMemo(
    () => products.find((product) => product.id === selectedProductId) ?? null,
    [products, selectedProductId],
  );

  const chartData = useMemo(() => {
    const ordered = [...history].reverse();
    const values = ordered.map((item) => item.price);
    return {
      ordered,
      values,
      points: buildSparklinePoints(values),
      min: values.length ? Math.min(...values) : null,
      max: values.length ? Math.max(...values) : null,
    };
  }, [history]);

  const alertStatus = useMemo(() => {
    if (history.length < 2) {
      return null;
    }

    const [current, previous] = history;
    if (!previous.price) {
      return null;
    }

    const delta = current.price - previous.price;
    const variationPercent = (delta / previous.price) * 100;

    if (Math.abs(variationPercent) < alertThreshold) {
      return {
        level: "neutral",
        variationPercent,
        current,
        previous,
      };
    }

    return {
      level: variationPercent < 0 ? "good" : "warning",
      variationPercent,
      current,
      previous,
    };
  }, [history, alertThreshold]);

  async function loadProducts() {
    setLoading(true);
    try {
      const data = await api.listProducts();
      setProducts(data);
      if (!selectedProductId && data.length > 0) {
        setSelectedProductId(data[0].id);
      }
    } catch (error) {
      setMessage(error.message);
    } finally {
      setLoading(false);
    }
  }

  async function loadHistory(productId) {
    if (!productId) {
      setHistory([]);
      return;
    }

    try {
      const data = await api.getProductHistory(productId);
      setHistory(data.history ?? []);
    } catch (error) {
      setMessage(error.message);
    }
  }

  async function handleCreateProduct(event) {
    event.preventDefault();
    setMessage("");

    if (!form.name.trim() || !form.url.trim()) {
      setMessage("Preencha nome e URL do produto.");
      return;
    }

    try {
      setLoading(true);
      await api.createProduct({ name: form.name.trim(), url: form.url.trim() });
      setForm({ name: "", url: "" });
      setMessage("Produto cadastrado com sucesso.");
      await loadProducts();
    } catch (error) {
      setMessage(error.message);
    } finally {
      setLoading(false);
    }
  }

  async function handleScrapeNow() {
    if (!selectedProductId) {
      setMessage("Selecione um produto para executar o scraping.");
      return;
    }

    try {
      setLoading(true);
      const result = await api.scrapeProduct(selectedProductId);
      setMessage(
        `Coleta concluida: ${currencyFormatter.format(result.price)} em ${formatDate(result.collected_at)}`,
      );
      await loadProducts();
      await loadHistory(selectedProductId);
    } catch (error) {
      setMessage(error.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadProducts();
  }, []);

  useEffect(() => {
    loadHistory(selectedProductId);
  }, [selectedProductId]);

  useEffect(() => {
    globalThis.localStorage?.setItem("pm-alert-threshold", String(alertThreshold));
  }, [alertThreshold]);

  return (
    <main className="page">
      <section className="hero">
        <p className="eyebrow">PriceMonitor</p>
        <h1>Monitoramento inteligente de precos para decisao de compra e venda</h1>
        <p>
          Cadastre produtos, colete o preco atual com scraping e acompanhe o historico para identificar
          variacoes e oportunidades.
        </p>
      </section>

      <section className="grid">
        <article className="card">
          <h2>Cadastrar produto</h2>
          <form onSubmit={handleCreateProduct} className="form">
            <label>
              Nome
              <input
                value={form.name}
                onChange={(event) => setForm((prev) => ({ ...prev, name: event.target.value }))}
                placeholder="Ex.: Notebook XYZ"
              />
            </label>
            <label>
              URL do produto
              <input
                value={form.url}
                onChange={(event) => setForm((prev) => ({ ...prev, url: event.target.value }))}
                placeholder="https://loja.com/produto"
              />
            </label>
            <button type="submit" disabled={loading}>Cadastrar</button>
          </form>
          {message ? <p className="message">{message}</p> : null}
        </article>

        <article className="card">
          <div className="card-header">
            <h2>Produtos monitorados</h2>
            <button onClick={handleScrapeNow} disabled={loading || !selectedProductId}>
              Coletar preco agora
            </button>
          </div>

          {products.length === 0 ? (
            <p>Nenhum produto cadastrado.</p>
          ) : (
            <ul className="list">
              {products.map((product) => (
                <li key={product.id}>
                  <button
                    className={product.id === selectedProductId ? "product-button active" : "product-button"}
                    onClick={() => setSelectedProductId(product.id)}
                  >
                    <span>{product.name}</span>
                    <strong>
                      {product.current_price !== null
                        ? currencyFormatter.format(product.current_price)
                        : "Sem coleta"}
                    </strong>
                  </button>
                </li>
              ))}
            </ul>
          )}
        </article>
      </section>

      <section className="card alert-card">
        <div className="alert-header">
          <h2>Alertas de variacao</h2>
          <label className="threshold-control">
            Sensibilidade (%)
            <input
              type="number"
              min="0.1"
              step="0.1"
              value={alertThreshold}
              onChange={(event) => {
                const value = Number(event.target.value);
                if (Number.isFinite(value) && value > 0) {
                  setAlertThreshold(value);
                }
              }}
            />
          </label>
        </div>

        {!selectedProduct ? (
          <p>Selecione um produto para habilitar os alertas.</p>
        ) : !alertStatus ? (
          <p>Sao necessarias pelo menos duas coletas para calcular variacao.</p>
        ) : (
          <div className={`alert-box ${alertStatus.level}`}>
            <p className="alert-title">
              Variacao recente: {formatVariation(alertStatus.variationPercent)}
            </p>
            <p>
              Ultima coleta: {currencyFormatter.format(alertStatus.current.price)} em {formatDate(alertStatus.current.collected_at)}
            </p>
            <p>
              Coleta anterior: {currencyFormatter.format(alertStatus.previous.price)} em {formatDate(alertStatus.previous.collected_at)}
            </p>
            {alertStatus.level === "warning" ? (
              <p className="alert-hint">Atencao: houve aumento acima do limite definido.</p>
            ) : null}
            {alertStatus.level === "good" ? (
              <p className="alert-hint">Oportunidade: houve queda relevante de preco.</p>
            ) : null}
            {alertStatus.level === "neutral" ? (
              <p className="alert-hint">Sem alerta critico no intervalo mais recente.</p>
            ) : null}
          </div>
        )}
      </section>

      <section className="card">
        <h2>Historico de preco</h2>
        {!selectedProduct ? (
          <p>Selecione um produto para visualizar o historico.</p>
        ) : history.length === 0 ? (
          <p>Sem historico para {selectedProduct.name}.</p>
        ) : (
          <>
            <div className="chart-panel" aria-label="Grafico de tendencia de preco">
              <div className="chart-meta">
                <span>
                  Minimo: {chartData.min !== null ? currencyFormatter.format(chartData.min) : "-"}
                </span>
                <span>
                  Maximo: {chartData.max !== null ? currencyFormatter.format(chartData.max) : "-"}
                </span>
                <span>
                  Coletas: {chartData.values.length}
                </span>
              </div>
              <svg viewBox="0 0 640 220" role="img">
                <defs>
                  <linearGradient id="line-gradient" x1="0" y1="0" x2="1" y2="0">
                    <stop offset="0%" stopColor="#005f73" />
                    <stop offset="100%" stopColor="#d97706" />
                  </linearGradient>
                </defs>
                <polyline className="chart-line" fill="none" points={chartData.points} />
              </svg>
            </div>

            <table>
              <thead>
                <tr>
                  <th>Data da coleta</th>
                  <th>Preco</th>
                </tr>
              </thead>
              <tbody>
                {history.map((item) => (
                  <tr key={item.id}>
                    <td>{formatDate(item.collected_at)}</td>
                    <td>{currencyFormatter.format(item.price)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </>
        )}
      </section>
    </main>
  );
}
