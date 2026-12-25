import "./globals.css";
export const metadata = { title: "শস্যবাড়ি | SOSHOBARI", description: "আমাদের শিকড়ের স্বাদ" };
export default function Layout({ children }) {
  return (<html lang="bn"><body className="bg-amber-50 font-sans leading-relaxed text-stone-800">{children}</body></html>);
}
