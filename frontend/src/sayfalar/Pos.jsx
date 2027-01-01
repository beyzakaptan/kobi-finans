import { useEffect, useState } from 'react'
import { API, para, kisaTarih } from '../yardimci.js'
 
const DURUM_YAZISI = {
  tamam: 'Tamam',
  fark_var: 'Eksik/fazla yatmış',
  yatmadi: 'Hiç yatmamış',
  bekleniyor: 'Bekleniyor',
}
 
function Pos() {
  const [veri, setVeri] = useState(null)
  const [hata, setHata] = useState(null)
 
  useEffect(() => {
    fetch(API + '/pos-mutabakat')
      .then((cevap) => cevap.json())
      .then((v) => setVeri(v))
      .catch(() => setHata("API'ye ulaşılamadı. uvicorn çalışıyor mu?"))
  }, [])
 
  if (hata) return <p className="hata">{hata}</p>
  if (!veri) return <p>Yükleniyor...</p>
 
  const { gunler, yanlis_komisyon } = veri
  const tamam = gunler.filter((g) => g.durum === 'tamam').length
  const sorunlu = gunler.filter((g) => g.durum === 'fark_var' || g.durum === 'yatmadi').length
  const toplamYatan = gunler.reduce((t, g) => t + g.bankaya_yatan, 0)
 
  return (
    <div>
      <h1>POS Mutabakatı</h1>
      <p>Bankanın POS satışlarından yatırdığı paranın ve kestiği komisyonun kontrolü</p>
 
      <div className="kutular">
        <div className="kutu yesil"><div className="sayi">{tamam}</div><div>gün tamam</div></div>
        <div className={'kutu ' + (sorunlu ? 'kirmizi' : 'yesil')}><div className="sayi">{sorunlu}</div><div>sorunlu gün</div></div>
        <div className={'kutu ' + (yanlis_komisyon.length ? 'kirmizi' : 'yesil')}><div className="sayi">{yanlis_komisyon.length}</div><div>yanlış komisyon</div></div>
        <div className="kutu"><div className="sayi">{para(toplamYatan)}</div><div>bankaya yatan toplam</div></div>
      </div>
 
      <table>
        <thead>
          <tr><th>Gün</th><th>POS net toplam</th><th>Bankaya yatan</th><th>Fark</th><th>Durum</th></tr>
        </thead>
        <tbody>
          {gunler.map((g) => (
            <tr key={g.gun} className={g.durum === 'tamam' ? '' : 'sorun'}>
              <td>{kisaTarih(g.gun)}</td>
              <td>{para(g.pos_net_toplam)}</td>
              <td>{para(g.bankaya_yatan)}</td>
              <td>{para(g.fark)}</td>
              <td>{DURUM_YAZISI[g.durum] || g.durum}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
 
export default Pos
 