import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import Layout from './components/Layout'
import CriteriaListsPage from './pages/CriteriaListsPage'
import GatesPage from './pages/GatesPage'
import HomePage from './pages/HomePage'
import StockPage from './pages/StockPage'
import StressTestPage from './pages/StressTestPage'
import ThemesPage from './pages/ThemesPage'
import WatchlistPage from './pages/WatchlistPage'

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<Layout />}>
          <Route path="/" element={<HomePage />} />
          <Route path="/lists" element={<CriteriaListsPage />} />
          <Route path="/watchlist" element={<WatchlistPage />} />
          <Route path="/stress-test" element={<StressTestPage />} />
          <Route path="/themes" element={<ThemesPage />} />
          <Route path="/gates" element={<GatesPage />} />
          <Route path="/stock/:symbol" element={<StockPage />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}
