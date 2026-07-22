import React, { useEffect, useState } from "react";
import { api } from "@/lib/api";
import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Tabs, TabsList, TabsTrigger, TabsContent } from "@/components/ui/tabs";
import { Copy, Download, Video, Image as ImageIcon, FileText, Sparkles } from "lucide-react";
import { toast } from "sonner";

const CATS = [
  { key: "photo", label: "Fotos", icon: ImageIcon },
  { key: "video", label: "Vídeos", icon: Video },
  { key: "story", label: "Stories", icon: Sparkles },
  { key: "logo", label: "Logos", icon: ImageIcon },
  { key: "banner", label: "Banners", icon: ImageIcon },
  { key: "caption", label: "Legendas", icon: FileText },
  { key: "pdf", label: "PDFs", icon: FileText },
];

export default function Materials() {
  const [items, setItems] = useState([]);
  const [cat, setCat] = useState("photo");

  useEffect(() => { api.get("/materials").then(r => setItems(r.data)).catch(() => {}); }, []);

  const filtered = items.filter(i => i.category === cat);

  const copyCaption = (text) => { navigator.clipboard.writeText(text); toast.success("Legenda copiada!"); };

  return (
    <div className="space-y-6" data-testid="materials-page">
      <div>
        <div className="text-xs uppercase tracking-[0.24em] font-bold text-gray-500">Materiais</div>
        <h1 className="font-display text-4xl font-bold text-gray-900 tracking-tight mt-1">Kit de divulgação</h1>
      </div>

      <Tabs value={cat} onValueChange={setCat}>
        <TabsList className="bg-white border border-gray-100 rounded-full p-1 h-auto flex-wrap">
          {CATS.map(c => (
            <TabsTrigger key={c.key} value={c.key} data-testid={`tab-${c.key}`} className="rounded-full data-[state=active]:bg-lavender-300 data-[state=active]:text-gray-900 px-4 py-2">
              <c.icon className="h-4 w-4 mr-2" strokeWidth={1.75} />{c.label}
            </TabsTrigger>
          ))}
        </TabsList>
        <TabsContent value={cat} className="mt-6">
          {cat === "caption" ? (
            <div className="grid gap-4">
              {filtered.map(m => (
                <Card key={m.id} className="rounded-3xl border-gray-100 p-6 fade-up" data-testid={`material-${m.id}`}>
                  <div className="font-display font-bold text-gray-900">{m.title}</div>
                  <p className="text-gray-700 mt-3 leading-relaxed">{m.caption_text}</p>
                  <Button onClick={() => copyCaption(m.caption_text)} className="mt-4 rounded-full bg-gray-900 text-white hover:bg-gray-800 press">
                    <Copy className="h-4 w-4 mr-2" />Copiar legenda
                  </Button>
                </Card>
              ))}
            </div>
          ) : (
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
              {filtered.map(m => (
                <Card key={m.id} className="rounded-3xl border-gray-100 overflow-hidden card-lift group fade-up" data-testid={`material-${m.id}`}>
                  {m.url && (m.category === "video" ? (
                    <video src={m.url} className="w-full aspect-square object-cover" controls />
                  ) : (
                    <img src={m.url} alt={m.title} className="w-full aspect-square object-cover" />
                  ))}
                  <div className="p-4 flex items-center justify-between">
                    <div>
                      <div className="font-semibold text-gray-900 text-sm">{m.title}</div>
                      {m.description && <div className="text-xs text-gray-500 mt-1">{m.description}</div>}
                    </div>
                    <a href={m.url} download target="_blank" rel="noreferrer">
                      <Button size="sm" variant="outline" className="rounded-full">
                        <Download className="h-4 w-4" />
                      </Button>
                    </a>
                  </div>
                </Card>
              ))}
            </div>
          )}
          {filtered.length === 0 && <div className="text-center py-16 text-gray-500">Nenhum item nesta categoria ainda.</div>}
        </TabsContent>
      </Tabs>
    </div>
  );
}
