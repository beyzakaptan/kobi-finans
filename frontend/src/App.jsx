import { useEffect, useState } from 'react'
import './App.css'

const API = 'http://127.0.0.1:8000'

function App() {
  const [satirlar, setSatirlar] = useState([])
  const [hata, setHata] = useState(null)
  const [sadeceSorunlar, setSadeceSorunlar] = useState(true)

  // Sayfa açılınca garsondan mutabakat sonucunu iste
  useEffect(() => {
    fetch(API + '/mutabakat')
      .then((cevap) => cevap.json())
      .then((veri) => setSatirlar(veri))
      .catch(() => setHata("API'ye ulaşılamadı. uvicorn çalışıyor mu?"))
  }, [])

  if (hata) return <p className="hata">{hata}</p>
  if (satirlar.length === 0) return <p className="sayfa">Yükleniyor...</p>

  // Tablonun sütun adları: ilk satırdaki başlıklar
  const sutunlar = Object.keys(satirlar[0])

  // Her durumdan kaç tane var? (eslesti: 37, yanlis_tutar: 3 gibi)
  const sayilar = {}
  satirlar.forEach((s) => {
    sayilar[s.durum] = (sayilar[s.durum] || 0) + 1
  })

  // Kutucuk işaretliyse sadece sorunlu satırları göster
  const gosterilen = sadeceSorunlar
    ? satirlar.filter((s) => s.durum !== 'eslesti')
    : satirlar

  return (
    <div className="sayfa">
      <h1>Mutabakat Sonuçları</h1>
      <p>Banka hareketleri ile şirket defterinin karşılaştırması</p>

      <div className="kutular">
        {Object.entries(sayilar).map(([durum, sayi]) => (
          <div className="kutu" key={durum}>
            <div className="sayi">{sayi}</div>
            <div>{durum}</div>
          </div>
        ))}
      </div>

      <label>
        <input
          type="checkbox"
          checked={sadeceSorunlar}
          onChange={() => setSadeceSorunlar(!sadeceSorunlar)}
        />
        {' '}Sadece sorunlu kayıtları göster
      </label>

      <table>
        <thead>
          <tr>
            {sutunlar.map((k) => <th key={k}>{k}</th>)}
          </tr>
        </thead>
        <tbody>
          {gosterilen.map((s, i) => (
            <tr key={i} className={s.durum !== 'eslesti' ? 'sorun' : ''}>
              {sutunlar.map((k) => <td key={k}>{String(s[k] ?? '')}</td>)}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

export default App
