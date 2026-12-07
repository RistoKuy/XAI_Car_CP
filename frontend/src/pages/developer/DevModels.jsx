import { useEffect, useState } from "react";
import { listModels, listTrainingJobs, rollbackToBaseline } from "../../services/api.js";

/** Halaman Model Registry Developer Portal yang menampilkan versi model, status aktif, dan metrik per split. */
export function DevModels() {
  const [models, setModels] = useState([]);
  const [modelsLoading, setModelsLoading] = useState(true);
  const [error, setError] = useState("");
  const [jobs, setJobs] = useState([]);
  const [jobsLoading, setJobsLoading] = useState(true);
  const [jobsError, setJobsError] = useState("");
  const [reason, setReason] = useState("");
  const [rollbackLoading, setRollbackLoading] = useState(false);
  const [rollbackError, setRollbackError] = useState("");
  const [rollbackResult, setRollbackResult] = useState(null);

  const refresh = async () => {
    setModelsLoading(true);
    setJobsLoading(true);
    try {
      const [modelData, jobData] = await Promise.all([listModels(), listTrainingJobs()]);
      setModels(modelData.models ?? []);
      setJobs(jobData.jobs ?? []);
      setError("");
      setJobsError("");
    } catch (e) {
      setError(e.message);
      setJobsError(e.message);
    } finally {
      setModelsLoading(false);
      setJobsLoading(false);
    }
  };

  useEffect(() => { refresh(); }, []);

  const rollback = async (e) => {
    e.preventDefault();
    setRollbackError("");
    setRollbackResult(null);
    setRollbackLoading(true);
    try {
      setRollbackResult(await rollbackToBaseline(reason));
      setReason("");
      await refresh();
    } catch (e) {
      setRollbackError(e.message);
    } finally {
      setRollbackLoading(false);
    }
  };

  return (
    <div className="grid gap-4">
      <div>
        <h1 className="text-2xl font-bold">Model Management</h1>
        <p className="mt-1 text-sm text-slate-400">Versi model, metrik evaluasi, status training, dan model aktif.</p>
      </div>
      {error && <p role="alert" className="text-sm text-red-400">{error}</p>}
      <form onSubmit={rollback} className="rounded-xl border border-slate-800 bg-slate-900 p-4">
        <h2 className="font-bold">Rollback ke baseline xgb-v1</h2>
        <label htmlFor="rollback-reason" className="mt-2 block text-sm text-slate-300">Alasan rollback</label>
        <input id="rollback-reason" value={reason} onChange={(e) => setReason(e.target.value)}
          minLength={3} maxLength={100} required
          className="mt-1 min-h-[44px] w-full rounded-lg border border-slate-700 bg-slate-950 px-3 text-slate-100" />
        <button type="submit" disabled={rollbackLoading}
          className="mt-3 min-h-[44px] cursor-pointer rounded-lg bg-amber-400 px-4 py-2 font-bold text-slate-950 hover:bg-amber-300 active:bg-amber-500 disabled:cursor-not-allowed disabled:opacity-50">
          {rollbackLoading ? "Memproses rollback..." : "Kembalikan ke xgb-v1"}
        </button>
        {rollbackError && <p role="alert" className="mt-2 text-sm text-red-400">{rollbackError}</p>}
        {rollbackResult && (
          <p role="status" className="mt-2 text-sm text-slate-300">
            {rollbackResult.status === "activated"
              ? `Model aktif: ${rollbackResult.model_version}.`
              : `Pembangunan ${rollbackResult.model_version} masuk antrean training.`}
          </p>
        )}
      </form>
      {modelsLoading && <p role="status" className="text-sm text-slate-400">Memuat daftar model.</p>}
      {!modelsLoading && !error && models.length === 0 && (
        <p className="text-sm text-slate-400">Belum ada model terdaftar.</p>
      )}
      {models.map((m) => (
        <section key={m.model_version} className="rounded-xl border border-slate-800 bg-slate-900 p-4" aria-label={`Model ${m.model_version}`}>
          <p className="font-bold">
            {m.model_version}
            {m.active && (
              <span className="ml-2 rounded bg-emerald-400 px-2 py-0.5 text-xs font-extrabold text-slate-950">ACTIVE</span>
            )}
          </p>
          <p className="text-sm text-slate-400">{m.model_name} | dataset: {m.dataset_id ?? "-"}</p>
          {Object.entries(m.metrics ?? {}).map(([split, met]) => (
            <dl key={split} className="mt-2 grid grid-cols-2 gap-2 rounded-lg bg-slate-950 p-3 text-sm sm:grid-cols-4">
              <div className="col-span-2 sm:col-span-4"><dt className="text-slate-400">Split</dt><dd className="font-bold">{split}</dd></div>
              <div><dt className="text-slate-400">MAE</dt><dd className="font-bold">{met.mae}</dd></div>
              <div><dt className="text-slate-400">RMSE</dt><dd className="font-bold">{met.rmse}</dd></div>
              <div><dt className="text-slate-400">MAPE</dt><dd className="font-bold">{met.mape}</dd></div>
              <div><dt className="text-slate-400">R2</dt><dd className="font-bold">{met.r2}</dd></div>
            </dl>
          ))}
        </section>
      ))}
      <section className="rounded-xl border border-slate-800 bg-slate-900 p-4">
        <div className="flex items-center justify-between gap-3">
          <h2 className="font-bold">Training jobs</h2>
          <button type="button" onClick={refresh} disabled={jobsLoading}
            className="min-h-[44px] rounded-lg border border-slate-700 px-3 py-2 text-sm hover:bg-slate-800 active:bg-slate-700 disabled:cursor-not-allowed disabled:opacity-50">
            Refresh
          </button>
        </div>
        {jobsLoading && <p role="status" className="mt-2 text-sm text-slate-400">Memuat status training.</p>}
        {jobsError && <p role="alert" className="mt-2 text-sm text-red-400">{jobsError}</p>}
        {!jobsLoading && !jobsError && jobs.length === 0 && (
          <p className="mt-2 text-sm text-slate-400">Belum ada job training.</p>
        )}
        <ul className="mt-3 grid gap-2">
          {jobs.map((job) => (
            <li key={job.training_job_id} className="rounded-lg border border-slate-700 px-3 py-2 text-sm">
              <p className="font-bold">{job.model_version}: {job.status}</p>
              <p className="text-slate-400">Sumber: {job.source_type}</p>
              {job.error_message && <p role="alert" className="text-red-400">{job.error_message}</p>}
            </li>
          ))}
        </ul>
      </section>
    </div>
  );
}
