import { useEffect, useState } from 'react';
import { api } from '../services/api';
import type { Dataset } from '../services/api';

export default function DatasetList() {
  const [datasets, setDatasets] = useState<Dataset[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.getDatasets()
      .then(data => setDatasets(data))
      .catch(err => {
        console.error(err);
        alert('Failed to fetch datasets. Is the Python API running on port 8092?');
      })
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <div className="p-8 text-xl">Loading datasets...</div>;

  return (
    <div className="p-8">
      <h1 className="text-3xl font-bold text-gray-800 mb-6">Dataset Explorer</h1>
      
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {datasets.map(ds => (
          <div key={ds.id} className="bg-white p-6 rounded-lg shadow border-t-4 border-blue-500">
            <h2 className="text-xl font-bold text-gray-800 mb-2">{ds.name}</h2>
            <p className="text-gray-600 text-sm mb-4 line-clamp-2">{ds.description}</p>
            <div className="flex justify-between items-center text-sm text-gray-500 mt-auto">
              <span className="bg-gray-100 px-2 py-1 rounded">{ds.license}</span>
              <span>{new Date(ds.created_at).toLocaleDateString()}</span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}