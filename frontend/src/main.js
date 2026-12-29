import './app.css'
import './lightTheme.css'

// Light theme (☀️/🌙 button next to "Open Additional Info"): applied before
// the app mounts so a light-theme visitor never sees the dark page flash.
// Dark is the default; only a saved "light" switches it.
try {
  if (localStorage.getItem('phantom.theme') === 'light') {
    document.documentElement.setAttribute('data-theme', 'light')
  }
} catch (e) { /* private window: dark */ }
import { preloadSiteInfo } from './lib/rx'

// The variant is a build-time define, not a rewrite of this file — see the
// "Which S-meter variant is this?" block in vite.config.js.  Keeping this file
// constant is what lets build-all.sh build the variants in parallel.
//
// App is imported only after preloadSiteInfo(): several modules read the
// site information at load time, and on a page for a second receiver it has
// to be that receiver's (see siteInfo.js).
let app = null

preloadSiteInfo().then(async () => {
  const { default: App } = await import('./App.svelte')
  const { setRx, fetchSiteInfoFor } = await import('./lib/rx')
  const { reloadSiteInfo } = await import('./siteInfo.js')
  const { registerSwitcher } = await import('./lib/rxSwitch.js')
  const { rebuildForReceiver } = await import('./lib/backend.js')
  const mount = () => {
    app = new App({
      target: document.getElementById('app'),
      props: { smeter: __PHANTOM_SMETER__, layout: __PHANTOM_LAYOUT__ }
    })
  }
  mount()

  // Another receiver of this station without a page reload (lib/rxSwitch.js):
  // the page is taken down - its sockets close, audio.js keeps the running
  // AudioContext for the next page (window.__phantomRxSwitching) - the address
  // changes, that receiver's site information is loaded, and the page starts
  // again on it. Any failure falls back to loading the address.
  let busy = false
  // True when the page at u loads the same main script as this page. Vite
  // names the script by a hash of the whole build, so any difference (another
  // bands-config.js, another version) gives another name. Unreadable: false,
  // and the caller loads the page.
  const sameBuild = async (u) => {
    try {
      const r = await fetch(u.pathname + '?rx=' + encodeURIComponent(u.searchParams.get('rx') || ''),
        { cache: 'no-cache' })
      if (!r.ok) return false
      const doc = new DOMParser().parseFromString(await r.text(), 'text/html')
      const s = doc.querySelector('script[type="module"][src]')
      if (!s) return false
      return new URL(s.getAttribute('src'), u.href).pathname === new URL(import.meta.url).pathname
    } catch (e) {
      return false
    }
  }
  let shownRx = new URLSearchParams(window.location.search).get('rx') || ''
  const switchTo = async (url, push) => {
    if (busy) return
    busy = true
    const u = new URL(url, window.location.href)
    const target = document.getElementById('app')
    try {
      const id = u.searchParams.get('rx') || ''
      // Only a receiver served by this same page build can take over this
      // page: bands-config.js, the S-meter variant and the code itself are
      // built in. A separate PhantomSDR server behind the proxy has its own
      // build, so it gets a normal page load (its own bands-config.js).
      if (!(await sameBuild(u))) {
        console.info('[rxSwitch] page load: that receiver is served by another page build')
        window.location.href = u.href
        return
      }
      // The new receiver's site information first, while this page still
      // shows: the swap below is then one step, with no empty page between.
      const info = id ? await fetchSiteInfoFor(id) : null
      // Hold the page's height and the scroll position over the swap, so the
      // new page appears where the old one was instead of jumping to the top.
      const y = window.scrollY
      if (target) target.style.minHeight = target.offsetHeight + 'px'
      window.__phantomRxSwitching = true
      try {
        if (app) app.$destroy()
      } finally {
        window.__phantomRxSwitching = false
        app = null
      }
      if (push) window.history.pushState({ phantomRx: id }, '', u.href)
      shownRx = id
      setRx(id)
      window.__PHANTOM_SITE_INFO__ = info || undefined
      if (!info) await preloadSiteInfo(true)
      reloadSiteInfo()
      rebuildForReceiver()
      mount()
      window.scrollTo(0, y)
      // Let the new page lay itself out, then release the held height.
      setTimeout(() => {
        if (target) target.style.minHeight = ''
      }, 1500)
    } catch (e) {
      console.warn('[rxSwitch] switch failed, loading the page', e)
      window.location.href = u.href
    } finally {
      busy = false
    }
  }
  registerSwitcher(switchTo)

  // Back / Forward between receivers: the same switch, without a new entry.
  window.addEventListener('popstate', () => {
    const now = new URLSearchParams(window.location.search).get('rx') || ''
    if (now !== shownRx) switchTo(window.location.href, false)
  })
})
