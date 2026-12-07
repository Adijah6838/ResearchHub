import { useState } from 'react';
import DatasetList from './components/DatasetList';
import PipelineTester from './components/PipelineTester';

function App() {
  const [activeTab, setActiveTab] = useState('datasets');

  return (
    <div className="min-h-screen flex flex-col">
      <nav className="bg-slate-800 text-white shadow-md">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            <div className="flex items-center">
              <span className="font-bold text-xl tracking-wider text-indigo-400">RESEARCHHUB</span>
            </div>
            <div className="flex space-x-4">
              <button 
                onClick={() => setActiveTab('datasets')}
                className={`px-3 py-2 rounded-md text-sm font-medium ${activeTab === 'datasets' ? 'bg-slate-900 text-white' : 'text-gray-300 hover:bg-slate-700 hover:text-white'}`}
              >
                Datasets
              </button>
              <button 
                onClick={() => setActiveTab('pipelines')}
                className={`px-3 py-2 rounded-md text-sm font-medium ${activeTab === 'pipelines' ? 'bg-slate-900 text-white' : 'text-gray-300 hover:bg-slate-700 hover:text-white'}`}
              >
                Pipeline Scheduler
              </button>
            </div>
          </div>
        </div>
      </nav>

      <main className="flex-1 max-w-7xl w-full mx-auto">
        {activeTab === 'datasets' && <DatasetList />}
        {activeTab === 'pipelines' && <PipelineTester />}
      </main>
    </div>
  );
}

export default App;