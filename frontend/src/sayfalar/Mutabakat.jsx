import { useEffect, useState } from 'react'
import { API } from '../yardimci.js'

function Mutabakat() {
  const [satirlar, setSatirlar] = useState([])
  const [hata, setHata] = useState(null)
  const [sadeceSorunlar, setSadeceSorunlar] = useState(true)

  useEffect(() => {
    fetch(API + '/mutabakat')
      .then((cevap) => cevap.json())
      .then((veri) => setSatirlar(veri))
      .catch(() => setHata("API'ye ulaşılamadı. uvicorn çalışıyor mu?"))
  }, [])

  if (hata) return <p className="hata">{hata}</p>
  if (satirlar.length === 0) return <p>Yükleniyor...</p>

  const sutunlar = Object.keys(satirlar[0])
  const sayilar = {}
  satirlar.forEach((s) => {
    sayilar[s.durum] = (sayilar[s.durum] || 0) + 1
  })
  const gosterilen = sadeceSorunlar ? satirlar.filter((s) => s.durum !== 'eslesti') : satirlar

  return (
    <div>
      <h1>Defter Mutabakatı</h1>
      <p>Banka hareketleri ile şirket defterinin karşılaştırması</p>

      <div className="kutular">
        {Object.entries(sayilar).map(([durum, sayi]) => (
          <div className={'kutu ' + (durum === 'eslesti' ? 'yesil' : 'kirmizi')} key={durum}>
            <div className="sayi">{sayi}</div>
            <div>{durum}</div>
          </div>
        ))}
      </div>

      <label>
        <input type="checkbox" checked={sadeceSorunlar} onChange={() => setSadeceSorunlar(!sadeceSorunlar)} />
        {' '}Sadece sorunlu kayıtları göster
      </label>

      <table>
        <thead>
          <tr>{sutunlar.map((k) => <th key={k}>{k}</th>)}</tr>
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

export default Mutabakat
