import { t, tSpec, productName, productDesc, productCategory, productSpecs, productIndustries } from '../i18n'
import { imgSrc } from '../hooks/useApi'

export default function CompareView({ lang, compareList, onRemove, onClear, brandColors }) {
  if (!compareList.length) {
    return (
      <div className="compare-empty">
        <h2>{t(lang, 'compareTitle')}</h2>
        <p>{t(lang, 'compareEmptyDesc')}</p>
      </div>
    )
  }

  // Collect spec keys from both legacy `specs` and the richer `specs_table_zh`
  // so the comparison table stays in sync with what ProductModal shows.
  const allSpecKeys = new Set()
  compareList.forEach(p => {
    Object.keys(p.specs || {}).forEach(k => allSpecKeys.add(k))
    Object.keys(p.specs_table_zh || {}).forEach(k => allSpecKeys.add(k))
  })

  return (
    <div className="compare-view">
      <div className="compare-header">
        <h2>{t(lang, 'comparing', { count: compareList.length })}</h2>
        <button className="btn-clear" onClick={onClear}>{t(lang, 'clearAll')}</button>
      </div>
      <div className="compare-table-wrapper">
        <table className="compare-table">
          <thead>
            <tr>
              <th></th>
              {compareList.map(p => (
                <th key={p.id} style={{ borderTop: `3px solid ${brandColors[p.brand] || '#666'}` }}>
                  <div className="compare-th-content">
                    {p.image && <img src={imgSrc(p.image)} alt={p.model} className="compare-img" />}
                    <strong>{p.model}</strong>
                    <small>{p.brand}</small>
                    <button className="btn-remove" onClick={() => onRemove(p.id)}>{t(lang, 'remove')}</button>
                  </div>
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            <tr><td><strong>{t(lang, 'attrBrand')}</strong></td>{compareList.map(p => <td key={p.id}>{p.brand}</td>)}</tr>
            <tr><td><strong>{t(lang, 'attrCategory')}</strong></td>{compareList.map(p => <td key={p.id}>{productCategory(lang, p)}</td>)}</tr>
            <tr><td><strong>{t(lang, 'attrName')}</strong></td>{compareList.map(p => <td key={p.id}>{productName(lang, p)}</td>)}</tr>
            <tr><td><strong>{t(lang, 'attrDescription')}</strong></td>{compareList.map(p => <td key={p.id}>{productDesc(lang, p)}</td>)}</tr>
            {[...allSpecKeys].map(key => (
              <tr key={key}>
                <td><strong>{tSpec(lang, key)}</strong></td>
                {compareList.map(p => {
                  const specs = productSpecs(lang, p)
                  const val = specs[key]
                  return <td key={p.id}>{val != null ? (Array.isArray(val) ? val.join(', ') : String(val)) : '—'}</td>
                })}
              </tr>
            ))}
            <tr><td><strong>{t(lang, 'attrIndustries')}</strong></td>{compareList.map(p => <td key={p.id}>{productIndustries(lang, p).join(', ')}</td>)}</tr>
            <tr><td><strong>{t(lang, 'attrLink')}</strong></td>{compareList.map(p => <td key={p.id}>{p.url ? <a href={p.url} target="_blank" rel="noopener noreferrer">{t(lang, 'viewLink')}</a> : '—'}</td>)}</tr>
          </tbody>
        </table>
      </div>
    </div>
  )
}
