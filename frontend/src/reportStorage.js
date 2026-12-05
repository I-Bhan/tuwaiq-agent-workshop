const STORAGE_KEY = "maker-diagnostic-reports";
const MAX_REPORTS = 20;

export function loadSavedReports() {
  try {
    const reports = JSON.parse(globalThis.localStorage.getItem(STORAGE_KEY) || "[]");
    return Array.isArray(reports) ? reports.filter(report =>
      report && typeof report.id === "string" && typeof report.savedAt === "string"
    ) : [];
  } catch {
    return [];
  }
}

export function saveDiagnosticReport(report, currentReports = []) {
  const updated = [report, ...currentReports].slice(0, MAX_REPORTS);
  try {
    globalThis.localStorage.setItem(STORAGE_KEY, JSON.stringify(updated));
    return updated;
  } catch {
    return null;
  }
}
