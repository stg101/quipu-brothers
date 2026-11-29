import { useEffect, useState } from 'react';
import type { AtlasEvidence } from './ResearchAtlas';
type Row = Record<string, string>;
export type SimilarityEvidence = AtlasEvidence & {
  execution: { n_vectors: number; n_representatives: number; n_cluster: number; summaries: { view: string; p_holm2: number; ARI_mean: number }[] };
  categories: Row[]; examples: Row[]; profiles: Row[]; members: Row[]; neighbors: Row[]; blocks: Row[]; sensitivity: Row[]; separators: Row[];
};
export function useSimilarityEvidence() {
  const [data, setData] = useState<SimilarityEvidence | null>(null);
  const [error, setError] = useState('');
  useEffect(() => {
    const controller = new AbortController();
    fetch('/api/similarity-story', { signal: controller.signal })
      .then(async response => {
        if (!response.ok) throw Error('No se pudo leer el catálogo de semejanzas.');
        return response.json();
      }).then(setData).catch(e => { if (e.name !== 'AbortError') setError(e.message); });
    return () => controller.abort();
  }, []);
  return { data, error };
}
