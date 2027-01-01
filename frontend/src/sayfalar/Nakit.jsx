import { useEffect, useState } from 'react'
import {
  CartesianGrid, Line, LineChart, ReferenceLine, ResponsiveContainer, Tooltip, XAxis, YAxis,
} from 'recharts'
import { API, para, kisaTarih } from '../yardimci.js'

const ESIK = 20000

function Nakit() {
  const [gelirYuzdesi, setGelirYuzdesi] = useState(100)
  const [gunler, setGunler] = useState([])
  const [hata, setHata] = useState(null)

  // Kaydirici her degistiginde garsondan yeni tahmin iste
  useEffect(() => {
    fetch(`${API}/nakit-akisi?gelir_yuzdesi=${gelirYuzdesi}&esik=${ESIK}`)
      .then((cevap) => cevap.json())
      .then((veri) => setGunler(veri))
      .catch(() => setHata("API'ye ulaşılamadı. uvicorn çalışıyor mu?"))
  }, [gelirYuzdesi])

  if (hata) return <p className="hata">{hata}</p>
  if (gunler.length === 0) return <p>Yükleniyor...</p>

  const enDusuk = gunler.reduce((a, b) => (b.bakiye < a.bakiye ? b : a))
  const uyarilar = gunler.filter((g) => g.uyari !== '')
  const aySonu = gunler[gunler.length - 1].bakiye

  return (
    <div>
      <h1>Nakit Akışı ve Erken Uyarı</h1>
      <p>Geçmiş hareketlere ve yaklaşan ödemelere göre önümüzdeki 30 günün bakiye tahmini</p>

      <div className="kaydirici">
        <b>Ne olur?</b> Gelirler normalin <b>%{gelirYuzdesi}</b>'i olursa{' '}
        <input type="range" min="40" max="120" step="5" value={gelirYuzdesi}
          onChange={(e) => setGelirYuzdesi(Number(e.target.value))} />
      </div>

      {uyarilar.length > 0 ? (
        <div className="uyari-kutusu">
          <b>Dikkat!</b> {kisaTarih(uyarilar[0].tarih)} tarihinden itibaren {uyarilar.length} gün bakiye
          {' '}{para(ESIK)} eşiğinin altında. En düşük: {para(enDusuk.bakiye)} ({kisaTarih(enDusuk.tarih)}
          {enDusuk.not ? ', ' + enDusuk.not : ''}).
        </div>
      ) : (
        <div className="guvende-kutusu">Nakit durumu önümüzdeki 30 gün boyunca güvende görünüyor.</div>
      )}

      <div className="kutular">
        <div className="kutu"><div className="sayi">{para(aySonu)}</div><div>dönem sonu tahmini</div></div>
        <div className={'kutu ' + (enDusuk.bakiye < ESIK ? 'kirmizi' : 'yesil')}>
          <div className="sayi">{para(enDusuk.bakiye)}</div><div>en düşük bakiye ({kisaTarih(enDusuk.tarih)})</div>
        </div>
      </div>

      <div className="grafik">
        <ResponsiveContainer width="100%" height={360}>
          <LineChart data={gunler} margin={{ top: 10, right: 20, left: 20, bottom: 0 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#eee" />
            <XAxis dataKey="tarih" tickFormatter={kisaTarih} />
            <YAxis tickFormatter={(v) => (v / 1000).toFixed(0) + 'k'} />
            <Tooltip formatter={(v) => para(v)} labelFormatter={kisaTarih} />
            <ReferenceLine y={ESIK} stroke="#e8a33d" strokeDasharray="6 4" label="Eşik" />
            <ReferenceLine y={0} stroke="#d64545" />
            <Line type="monotone" dataKey="bakiye" name="Bakiye" stroke="#4f8cc9" strokeWidth={3} dot={false} />
          </LineChart>
        </ResponsiveContainer>
      </div>

      <table>
        <thead>
          <tr><th>Tarih</th><th>Giriş</th><th>Çıkış</th><th>Bakiye</th><th>Not</th></tr>
        </thead>
        <tbody>
          {gunler.map((g) => (
            <tr key={g.tarih} className={g.uyari === 'nakit_acigi' ? 'tehlike' : g.uyari ? 'sorun' : ''}>
              <td>{kisaTarih(g.tarih)}</td>
              <td>{para(g.giris)}</td>
              <td>{para(g.cikis)}</td>
              <td>{para(g.bakiye)}</td>
              <td>{g.not}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

export default Nakit
