import { NavLink, Route, Routes } from 'react-router'
import './App.css'
import Mutabakat from './sayfalar/Mutabakat.jsx'
import Pos from './sayfalar/Pos.jsx'
import Nakit from './sayfalar/Nakit.jsx'

function App() {
  return (
    <div className="duzen">
      <nav className="menu">
        <div className="logo">KOBİ Finans</div>
        <NavLink to="/" end>Defter Mutabakatı</NavLink>
        <NavLink to="/pos">POS Mutabakatı</NavLink>
        <NavLink to="/nakit">Nakit Akışı</NavLink>
      </nav>

      <main className="icerik">
        <Routes>
          <Route path="/" element={<Mutabakat />} />
          <Route path="/pos" element={<Pos />} />
          <Route path="/nakit" element={<Nakit />} />
        </Routes>
      </main>
    </div>
  )
}

export default App
