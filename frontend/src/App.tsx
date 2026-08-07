import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import { Layout } from './components/Layout'
import { ChecklistsPage } from './pages/ChecklistsPage'
import { FrameworkPage } from './pages/FrameworkPage'
import { HomePage } from './pages/HomePage'
import { PipelinePage } from './pages/PipelinePage'
import { PositiveStackPage } from './pages/PositiveStackPage'
import { ScorecardPage } from './pages/ScorecardPage'
import { ScreenerPage } from './pages/ScreenerPage'
import { SectorsPage } from './pages/SectorsPage'
import { StockPage } from './pages/StockPage'

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<Layout />}>
          <Route index element={<HomePage />} />
          <Route path="positive-stack" element={<PositiveStackPage />} />
          <Route path="framework" element={<FrameworkPage />} />
          <Route path="sectors" element={<SectorsPage />} />
          <Route path="screener" element={<ScreenerPage />} />
          <Route path="pipeline" element={<PipelinePage />} />
          <Route path="scorecard" element={<ScorecardPage />} />
          <Route path="checklists" element={<ChecklistsPage />} />
          <Route path="stock/:symbol" element={<StockPage />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}
