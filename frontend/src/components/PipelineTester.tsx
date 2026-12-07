import { useState } from 'react';
import { api } from '../services/api';
import type { ScheduleResult } from '../services/api';

export default function PipelineTester() {
  const [result, setResult] = useState<ScheduleResult | null>(null);

  const testValid = async () => {
    const res = await api.validatePipeline(
      [{ key: "A", type: "extract" }, { key: "B", type: "clean" }, { key: "C", type: "load" }],
      [{ from: "A", to: "B" }, { from: "B", to: "C" }]
    );
    setResult(res);
  };

  const testCyclic = async () => {
    const res = await api.validatePipeline(
      [{ key: "A", type: "extract" }, { key: "B", type: "clean" }],
      [{ from: "A", to: "B" }, { from: "B", to: "A" }]
    );
    setResult(res);
  };

  return (
    <div className="p-8 max-w-2xl">
      <h1 className="text-3xl font-bold text-gray-800 mb-6">Pipeline Scheduler</h1>
      
      <div className="bg-white p-6 rounded-lg shadow space-y-4 mb-6 flex space-x-4">
        <button onClick={testValid} className="bg-blue-600 text-white px-4 py-2 rounded shadow hover:bg-blue-700">
          Test Valid DAG (A→B→C)
        </button>
        <button onClick={testCyclic} className="bg-red-600 text-white px-4 py-2 rounded shadow hover:bg-red-700">
          Test Cyclic DAG (A↔B)
        </button>
      </div>

      {result && (
        <div className={`p-6 rounded-lg shadow ${result.is_valid ? 'bg-green-50 border border-green-200' : 'bg-red-50 border border-red-200'}`}>
          <h2 className="text-xl font-bold mb-2">
            {result.is_valid ? '✅ Pipeline is Valid' : '❌ Pipeline Invalid'}
          </h2>
          {result.is_valid ? (
            <p className="text-green-800">Execution Order: <strong>{result.execution_order.join(' → ')}</strong></p>
          ) : (
            <p className="text-red-700 font-semibold">{result.error}</p>
          )}
        </div>
      )}
    </div>
  );
}