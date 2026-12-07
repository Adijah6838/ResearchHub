import axios from 'axios';

const PYTHON_API = 'http://localhost:8092';
const GO_API = 'http://localhost:8090';

export interface Dataset {
  id: number;
  name: string;
  description: string;
  owner_id: number;
  license: string;
  created_at: string;
}

export interface ScheduleResult {
  execution_order: string[];
  is_valid: boolean;
  error?: string;
}

export const api = {
  getDatasets: async (): Promise<Dataset[]> => {
    const res = await axios.get(`${PYTHON_API}/api/datasets`);
    return res.data;
  },

  validatePipeline: async (nodes: any[], edges: any[]): Promise<ScheduleResult> => {
    const res = await axios.post(`${GO_API}/api/schedule`, { nodes, edges });
    return res.data;
  }
};