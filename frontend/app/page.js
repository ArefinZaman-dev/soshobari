"use client";
import { useEffect, useRef, useState } from "react";

const post = (url, body) => fetch(url, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });

const field = "w-full rounded-lg border border-stone-300 bg-white p-2.5";
const btn = "rounded-lg bg-emerald-900 px-4 py-2 text-white hover:bg-emerald-800 disabled:opacity-50";

const tagline = "আমাদের শিকড়ের স্বাদ, বিশ্বাসের সাথে প্রতিটি ঘরে।";

export default function Home() {
  const [products, setProducts] = useState([]);
  const [zones, setZones] = useState([]);
  const [cart, setCart] = useState({});
  const [zone, setZone] = useState("");
  const [msg, setMsg] = useState("");
  const [track, setTrack] = useState("");
  const [busy, setBusy] = useState(false);
  const key = useRef(null);
  const [selected, setSelected] = useState(null);
  const [cartOpen, setCartOpen] = useState(false);
  const [restored, setRestored] = useState(false);

  useEffect(() => {
    try { setCart(JSON.parse(localStorage.getItem("cart")) || {}); } catch {}
    setRestored(true);
  }, []);
  useEffect(() => {
    if (restored) try { localStorage.setItem("cart", JSON.stringify(cart)); } catch {}
  }, [cart, restored]);

  async function load() {
    try {
      const [p, z] = await Promise.all([fetch("/api/products/"), fetch("/api/zones/")]);
      if (!p.ok || !z.ok) throw new Error();
      setProducts(await p.json());
      setZones(await z.json());
    } catch { setMsg("Products load হয়নি। একটু পরে page refresh করুন।"); }
  }
  useEffect(() => { load(); }, []);

  const variants = products.flatMap((p) => p.variants.map((v) => ({ ...v, name: `${p.name} (${v.label})` })));
  const lines = variants.filter((v) => cart[v.id]);
  const subtotal = lines.reduce((sum, v) => sum + Number(v.price) * cart[v.id], 0);
  const charge = Number(zones.find((z) => String(z.id) === zone)?.charge ?? 0);

  const count = lines.reduce((sum, v) => sum + cart[v.id], 0);
  const sizes = selected ? [...selected.variants].sort((a, b) => Number(a.price) - Number(b.price)) : [];
  function addToCart(v) {
    setQty(v, (cart[v.id] || 0) + 1);
    setSelected(null);
    setCartOpen(true);
  }

  function setQty(v, qty) {
    key.current = null;
    setMsg("");
    setCart({ ...cart, [v.id]: Math.max(0, Math.min(qty, v.stock, 100)) });
  }

  async function order(e) {
    e.preventDefault();
    const data = Object.fromEntries(new FormData(e.target));
    key.current ??= crypto.randomUUID();
    setBusy(true);
    try {
      const r = await post("/api/orders/", { ...data, key: key.current, zone_id: zone, items: lines.map((v) => ({ variant: v.id, quantity: cart[v.id] })) });
      const out = await r.json();
      if (r.ok) {
        setMsg(`ধন্যবাদ! আপনার Order পেয়েছি। Order Number: ${out.number}, মোট: ৳${out.total} (Cash on Delivery)। Number-টি লিখে রাখুন, Track করতে লাগবে।`);
        setCart({}); key.current = null; load();
      } else setMsg(out.error || "ফর্মের তথ্য ও মোবাইল নম্বর ঠিক আছে কিনা দেখুন।");
    } catch { setMsg("Internet সমস্যা হয়েছে। আবার চেষ্টা করুন।"); }
    setBusy(false);
  }

  async function find(e) {
    e.preventDefault();
    try {
      const r = await post("/api/orders/track/", Object.fromEntries(new FormData(e.target)));
      const out = await r.json();
      setTrack(r.ok ? `Order Status: ${out.status}, মোট: ৳${out.total}` : out.error || "আবার চেষ্টা করুন।");
    } catch { setTrack("Internet সমস্যা হয়েছে।"); }
  }

  return (
    <>
      <header className="flex flex-col items-center border-b-4 border-emerald-900 bg-white px-4 py-6 text-center text-[#1F5132]" style={{ fontFamily: "'Noto Serif Bengali', serif" }}>
        <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Serif+Bengali:wght@500;800&display=swap" />
        <img src="/logo.svg" alt="" className="h-20 w-20 sm:h-28 sm:w-28" />
        <h1 className="text-3xl font-extrabold sm:text-5xl leading-snug">শস্যবাড়ি</h1>
        <div className="text-sm font-extrabold tracking-[0.4em] text-[#8A5A0B]">SOSHOBARI</div>
        <div className="mt-3 w-full overflow-hidden whitespace-nowrap text-lg font-medium sm:text-2xl">
          <div className="ticker">
            <span>{tagline}</span>
            <span aria-hidden="true">{tagline}</span>
          </div>
        </div>
      </header>
      <main className="mx-auto max-w-5xl px-4 pb-16">
        <ul className="mt-4 grid gap-2 text-center font-semibold text-emerald-900 sm:grid-cols-3">
          {["💵 Cash on Delivery: Product হাতে পেয়ে টাকা দিন", "🚚 সারা বাংলাদেশে Home Delivery", "📦 Order Number দিয়ে সহজে Track করুন"].map((x) => <li key={x} className="rounded-xl bg-white p-3 shadow-sm">{x}</li>)}
        </ul>

        <h2 className="mb-3 mt-10 text-2xl font-bold text-emerald-900">আমাদের Products</h2>
        <div className="grid grid-cols-2 gap-3 sm:gap-4 md:grid-cols-3 lg:grid-cols-4">
          {products.map((p) => (
            <button key={p.slug} onClick={() => { setSelected(p); }} className="rounded-xl bg-white p-3 text-left shadow-sm hover:shadow-md">
              {p.image ? <img className="aspect-[4/3] w-full rounded-lg object-cover" src={p.image} alt={p.name} /> : <div className="grid aspect-[4/3] place-items-center rounded-lg bg-amber-100 text-stone-500">Sample ছবি</div>}
              <h3 className="mt-2 text-lg font-semibold">{p.name}</h3>
            </button>
          ))}
        </div>
        {!cartOpen && <p role="status"><strong>{msg}</strong></p>}
        <button className={`${btn} fixed bottom-4 right-4 z-10 shadow-lg`} onClick={() => setCartOpen(true)}>🛒 Cart ({count})</button>

        {selected && (
          <div className="fixed inset-0 z-20 flex items-end justify-center bg-black/50 sm:items-center sm:p-4" onClick={() => setSelected(null)}>
            <div role="dialog" aria-label={selected.name} className="max-h-[85dvh] w-full max-w-2xl overflow-y-auto rounded-t-2xl bg-amber-50 p-4 sm:rounded-2xl" onClick={(e) => e.stopPropagation()}>
              <div className="mb-3 flex items-center justify-between">
                <h3 className="text-xl font-bold text-emerald-900">{selected.name}</h3>
                <button className="px-3 py-1 text-2xl" aria-label="Close" onClick={() => setSelected(null)}>×</button>
              </div>
              {selected.description && <p className="mb-3">{selected.description}</p>}
              <div className="grid grid-cols-2 gap-3 sm:grid-cols-3">
                {sizes.map((v) => (
                  <div key={v.id} className="flex flex-col rounded-xl bg-white p-2 text-center shadow-sm">
                    {v.image || selected.image ? <img className="aspect-square w-full rounded-lg object-cover" src={v.image || selected.image} alt={`${selected.name} ${v.label}`} /> : <div className="grid aspect-square place-items-center rounded-lg bg-amber-100 text-stone-500">Sample ছবি</div>}
                    <p className="mt-2 font-semibold">{v.label}</p>
                    <p className="mb-2 text-lg font-bold text-emerald-900">৳{Number(v.price)}</p>
                    <button className={`${btn} mt-auto text-sm`} disabled={(cart[v.id] || 0) >= Math.min(v.stock, 100)} onClick={() => addToCart(v)}>{v.stock ? "Cart-এ যোগ করুন" : "Stock শেষ"}</button>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}

        {cartOpen && (
          <div className="fixed inset-0 z-20 bg-black/50" onClick={() => setCartOpen(false)}>
            <aside className="ml-auto h-full w-full max-w-md overflow-y-auto bg-amber-50 p-4" onClick={(e) => e.stopPropagation()}>
              <button className={btn} onClick={() => setCartOpen(false)}>← আরও Shopping করুন</button>
              <h2 className="my-3 text-2xl font-bold text-emerald-900">আপনার Cart</h2>
              {!lines.length && <p>আপনার Cart এখন খালি। পছন্দের Product যোগ করুন।</p>}
              {lines.map((v) => (
                <p className="mb-2" key={v.id}>{v.name} × {cart[v.id]} = ৳{Number(v.price) * cart[v.id]}{" "}
                  <button className={btn} onClick={() => setQty(v, cart[v.id] - 1)}>−</button>{" "}
                  <button className={btn} onClick={() => setQty(v, cart[v.id] + 1)}>+</button>
                </p>
              ))}
              <form className="space-y-3 rounded-xl bg-white p-4 shadow-sm" onSubmit={order}>
          <input className={field} name="name" placeholder="আপনার পুরো নাম" required />
          <input className={field} name="phone" placeholder="Mobile Number (01XXXXXXXXX)" pattern="01[3-9][0-9]{8}" required />
          <input className={field} name="district" placeholder="জেলা" required />
          <input className={field} name="upazila" placeholder="উপজেলা/থানা" required />
          <textarea className={field} name="address" placeholder="পুরো Address (বাসা, রোড, এলাকা)" required />
          <select className={field} value={zone} onChange={(e) => { setZone(e.target.value); key.current = null; }} required>
            <option value="">Delivery Area বেছে নিন</option>
            {zones.map((z) => <option key={z.id} value={z.id}>{z.name} (৳{z.charge})</option>)}
          </select>
          <p>Products: ৳{subtotal} | Delivery: ৳{charge} | মোট: ৳{subtotal + charge}</p>
          <button className={`${btn} w-full`} disabled={busy || !lines.length}>Order Confirm করুন (Cash on Delivery)</button>
        </form>
              <p role="status"><strong>{msg}</strong></p>
            </aside>
          </div>
        )}

        <h2 className="mb-3 mt-10 text-2xl font-bold text-emerald-900">আপনার Order Track করুন</h2>
        <form className="space-y-3 rounded-xl bg-white p-4 shadow-sm" onSubmit={find}>
          <input className={field} name="number" placeholder="Order Number" required />
          <input className={field} name="phone" placeholder="Order-এ দেওয়া Mobile Number" required />
          <button className={btn}>Track করুন</button>
        </form>
        <p role="status">{track}</p>

        <h2 className="mb-3 mt-10 text-2xl font-bold text-emerald-900">কীভাবে Order করবেন?</h2>
        <ol className="grid gap-3 sm:grid-cols-3">
          {["পছন্দের Product আর Size বেছে Cart-এ যোগ করুন", "নাম, Mobile Number আর Address দিন", "Order Confirm করুন, Product হাতে পেয়ে টাকা দিন"].map((x, i) => <li key={x} className="rounded-xl bg-white p-4 shadow-sm"><strong className="text-2xl text-amber-600">{i + 1}</strong><p>{x}</p></li>)}
        </ol>

        <h2 className="mb-3 mt-10 text-2xl font-bold text-emerald-900">সাধারণ কিছু প্রশ্ন</h2>
        {[["Order করতে কি Account লাগবে?", "না, Account ছাড়াই Order করতে পারবেন।"],
          ["Payment কীভাবে করব?", "এখন শুধু Cash on Delivery চালু আছে।"],
          ["Delivery Charge কত?", zones.map((z) => `${z.name}: ৳${Number(z.charge)}`).join(", ") || "Order করার সময় দেখতে পাবেন।"]].map(([q, ans]) => (
          <details key={q} className="mb-2 rounded-xl bg-white p-4 shadow-sm"><summary className="cursor-pointer font-semibold">{q}</summary><p className="mt-2">{ans}</p></details>
        ))}
      </main>
      <footer className="bg-emerald-900 px-4 pb-20 pt-6 text-center text-white">
        <p className="font-bold text-amber-400">শস্যবাড়ি · SOSHOBARI</p>
        <p>{tagline}</p>
      </footer>
    </>
  );
}
