import { useEffect, useRef } from 'react'
import * as maplibregl from 'maplibre-gl'
import workerUrl from 'maplibre-gl/dist/maplibre-gl-worker.mjs?url'
import 'maplibre-gl/dist/maplibre-gl.css'
import { runApi, api } from '../services/api'

interface MapViewProps {
  layer: string
  color: string
  onSelect: (geoid: string) => void
}

export function MapView({ layer, color, onSelect }: MapViewProps) {
  const containerRef = useRef<HTMLDivElement | null>(null)
  const mapRef = useRef<maplibregl.Map | null>(null)
  const loadedRef = useRef(false)
  const onSelectRef = useRef(onSelect)
  onSelectRef.current = onSelect

  useEffect(() => {
    if (!containerRef.current || mapRef.current) return

    maplibregl.setWorkerUrl(workerUrl)
    const map = new maplibregl.Map({
      container: containerRef.current,
      style: 'https://basemaps.cartocdn.com/gl/dark-matter-gl-style/style.json',
      center: [-80.32, 25.72],
      zoom: 9.25,
      attributionControl: false,
    })
    mapRef.current = map
    map.addControl(new maplibregl.NavigationControl({ visualizePitch: true }), 'top-right')
    map.addControl(new maplibregl.AttributionControl({ compact: true }), 'bottom-right')

    map.on('load', async () => {
      try {
        const data = await runApi(api.geojson())
        map.addSource('tracts', { type: 'geojson', data })
        map.addLayer({
          id: 'tracts-fill',
          type: 'fill',
          source: 'tracts',
          paint: {
            'fill-color': '#52606d',
            'fill-opacity': 0.72,
          },
        })
        map.addLayer({
          id: 'tracts-line',
          type: 'line',
          source: 'tracts',
          paint: {
            'line-color': 'rgba(255,255,255,0.23)',
            'line-width': 0.55,
          },
        })
        loadedRef.current = true
        updatePaint(map, layer, color)

        const popup = new maplibregl.Popup({ closeButton: false, closeOnClick: false, className: 'tract-popup' })
        map.on('mousemove', 'tracts-fill', (event: any) => {
          map.getCanvas().style.cursor = 'pointer'
          const feature = event.features?.[0]
          if (!feature) return
          const props = feature.properties as Record<string, unknown>
          popup
            .setLngLat(event.lngLat)
            .setHTML(`<strong>${props.name ?? 'Census tract'}</strong><br/>GEOID ${props.geography_id}<br/>Click for evidence panel`)
            .addTo(map)
        })
        map.on('mouseleave', 'tracts-fill', () => {
          map.getCanvas().style.cursor = ''
          popup.remove()
        })
        map.on('click', 'tracts-fill', (event: any) => {
          const feature = event.features?.[0]
          const geoid = feature?.properties?.geography_id
          if (geoid) onSelectRef.current(String(geoid))
        })
      } catch (error) {
        console.error('Map data failed', error)
      }
    })

    return () => {
      map.remove()
      mapRef.current = null
    }
  }, [])

  useEffect(() => {
    if (mapRef.current && loadedRef.current) updatePaint(mapRef.current, layer, color)
  }, [layer, color])

  return <div className="map-shell"><div ref={containerRef} className="map-canvas" /></div>
}

function updatePaint(map: maplibregl.Map, layer: string, color: string) {
  if (!map.getLayer('tracts-fill')) return
  const expression: unknown = [
    'case',
    ['has', layer],
    [
      'interpolate',
      ['linear'],
      ['get', layer],
      0, '#263238',
      25, '#315c72',
      50, '#3b8ea5',
      75, '#f2c14e',
      100, color,
    ],
    'rgba(95,105,115,0.42)',
  ]
  map.setPaintProperty('tracts-fill', 'fill-color', expression as never)
}
