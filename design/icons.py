"""ReefWatch ink icon set: hand-drawn, island-themed line icons (24x24).
Writes design/icons.css (mask-image overrides for the Font APEX classes the app uses)
and design/icons_preview.html. Run from repo root: python3 design/icons.py
"""
import urllib.parse, os, re

# Each icon: inner SVG markup drawn with stroke=currentColor-free black (used as a CSS mask).
I = {}
# --- navigation ---
I['dashboard'] = '<path d="M10.4 5.4c1.8-.6 3.6.2 4.8 1.6 1.2 1.4 2.2 3 2.2 5 0 2.2-1 4.4-2.8 5.6-1.6 1-3.8 1.2-5.4.2-1.4-.9-2.2-2.6-2.4-4.3-.2-1.9.4-3.6 1.2-5.2.6-1.2 1.2-2.5 2.4-2.9z"/><path d="M11.6 2.6c3.6-.2 7.6 2.2 8.6 6.4 1 4.4-.8 9.6-5.2 11.6-4.2 1.9-9.6.4-11.4-3.8C1.8 12.6 3.4 7 6.8 4.4" stroke-width="1.3" stroke-dasharray="1.6 2.2"/>'
I['camera'] = '<path d="M3.4 8.3c0-1.1.8-1.8 1.9-1.8h2.4l1.5-2.2c.2-.3.5-.4.9-.4h3.9c.4 0 .7.1.9.4l1.5 2.2h2.5c1.1 0 1.9.8 1.8 1.9l-.2 9.2c0 1-.8 1.8-1.8 1.8H5.3c-1 0-1.8-.8-1.8-1.8z"/><circle cx="12" cy="13" r="3.6"/><path d="M17.6 9.4h.6"/>'
I['map-marker'] = '<path d="M12 21.2c-3.3-3.6-6.4-7.4-6.3-11 .1-3.6 2.9-6.4 6.4-6.3 3.4.1 6.1 2.9 6 6.4-.1 3.6-3 7.3-6.1 10.9z"/><path d="M9.3 10.2c.9-.7 1.8-.7 2.7 0s1.8.7 2.7 0" stroke-width="1.5"/>'
I['heartbeat'] = '<path d="M3.5 18.6c-.3-4.6 3.4-8.6 8.4-8.7 5-.1 8.8 3.8 8.6 8.6"/><path d="M6.4 18.4c0-3 2.5-5.6 5.6-5.6s5.5 2.6 5.5 5.6M9.3 18.3c.1-1.5 1.2-2.7 2.7-2.7s2.6 1.2 2.7 2.7" stroke-width="1.4"/><path d="M2.6 6.4h4.2l1.4-2.6 2 5 1.6-3.3.9 1h8.7" stroke-width="1.5"/>'
I['leaf'] = '<path d="M12 21.4v-6.6M12 14.8c-.2-2.3-1.6-3.6-3.6-4.4M8.4 10.4C7.2 8.8 7.6 6.5 6.6 4.7M8.4 10.4c-1.7-.1-3.2-.8-4.4-2.2M12 14.8c.4-3 2-4.6 4.2-5.6M16.2 9.2c.6-1.8 1.9-3.1 1.4-5.5M16.2 9.2c1.5.1 2.8-.4 3.9-1.5M12 12.4c.1-2.6.2-5.2-.4-8.2"/><path d="M7.6 21.4h8.8"/>'
I['trophy'] = '<path d="M6 13.6c0-3.4 2.6-5.6 5.4-5.6 1.2 0 2-.6 2.2-1.8.3-1.6 1.4-2.8 3-2.8 1.4 0 2.4 1 2.6 2.4l2 1.6c.4.4.2 1-.4 1.1l-2 .2c-.4 1.4-1 2.8-1 4.2.2 3.6-2.4 6.4-6 6.4S6 17.2 6 13.6z"/><circle cx="17" cy="5.6" r=".8" fill="#000" stroke="none"/><path d="M5.8 12.4c-1.4-.6-2.4-.2-3 .6M6 14.6c-1.2.1-2 .6-2.4 1.4M10.2 19.4l-.6 2.2M13.6 19.4l.4 2.2M9.4 13.4c1.2 1.4 2.8 2 4.6 1.6" stroke-width="1.5"/>'
I['comments-o'] = '<path d="M4.2 5.3c2.4-1.2 5.3-1.6 8.1-1.4 3.6.2 7.3 1.6 7.6 5.3.3 3.6-2.9 6-6.5 6.4-1.2.1-2.4 0-3.5-.2l-4.3 3.4.9-4.3c-1.9-.9-3.2-2.5-3.2-4.6 0-1.9.6-3.6.9-4.6z"/><path d="M8.1 9.7c1.4-1.3 3.1-1.6 4.6-.4.9.7 1.8.8 2.9.1M14.3 8.6l1.3 1.5" stroke-width="1.5"/>'
I['fire'] = '<path d="M12.4 3c.6 2.7 3.7 4.3 3.9 7.7.2 3.1-2 5.2-4.4 5.2-2.6 0-4.5-2.1-4.3-4.8.1-1.7 1-2.7 1.6-3.7.3 1.1.9 1.9 1.7 2.2-.3-2.6.3-4.9 1.5-6.6z"/><path d="M2.8 19.4c1.5-1 3-1 4.5 0s3 1 4.5 0 3-1 4.5 0 3 1 4.5 0" stroke-width="1.6"/>'
I['search'] = '<path d="M10.4 4c3.6-.2 6.5 2.6 6.6 6.1.1 3.6-2.6 6.5-6.2 6.7-3.6.2-6.6-2.6-6.7-6.1C3.9 7.1 6.8 4.2 10.4 4z"/><path d="M15.6 15.4l4.8 4.9"/><path d="M7.8 10.5c.7-.6 1.5-.9 2.4-.7" stroke-width="1.4"/>'
I['shield'] = '<path d="M12 3.2c2.2 1.4 4.8 2 7.4 1.9.4 6.4-1.6 12.5-7.4 15.7C6.3 17.6 4.3 11.5 4.6 5.1c2.6.1 5.2-.5 7.4-1.9z"/><path d="M8.6 12.1l2.4 2.4 4.4-5" stroke-width="1.7"/>'
I['history'] = '<path d="M6.6 3.6h10.8M6.6 20.4h10.8M7.6 3.8c-.2 3.4 1.7 5.6 4.4 8.2 2.7-2.6 4.6-4.8 4.4-8.2M7.6 20.2c-.2-3.4 1.7-5.6 4.4-8.2 2.7 2.6 4.6 4.8 4.4 8.2"/><path d="M8.8 18.1c1-.6 2.1-.6 3.2 0s2.2.6 3.2 0" stroke-width="1.4"/>'
I['sun-o'] = '<path d="M7.2 13.6c-.2-2.8 2-5.1 4.8-5.2 2.8 0 5 2.3 4.8 5.2"/><path d="M12 3.4v2.2M5.6 6.2l1.5 1.5M18.4 6.2l-1.5 1.5M2.9 12.4h2.1M19 12.4h2.1"/><path d="M2.8 17c1.5-1 3-1 4.5 0s3 1 4.5 0 3-1 4.5 0 3 1 4.5 0M5.8 20.6c1.2-.7 2.4-.7 3.7 0s2.5.7 3.7 0 2.4-.7 3.7 0" stroke-width="1.6"/>'
I['globe'] = '<path d="M12 3.4c4.8-.1 8.6 3.7 8.6 8.5 0 4.8-3.8 8.7-8.6 8.7-4.7 0-8.6-3.9-8.6-8.6 0-4.7 3.9-8.5 8.6-8.6z"/><path d="M12 3.6c-2.3 2.2-3.4 5.1-3.4 8.4 0 3.4 1.2 6.3 3.4 8.4 2.2-2.1 3.4-5 3.4-8.4 0-3.3-1.1-6.2-3.4-8.4zM3.8 9.4c5.4.8 11 .8 16.4 0M3.9 14.8c5.4-.7 10.8-.7 16.2.1" stroke-width="1.4"/>'
I['cloud-download'] = '<path d="M7.6 3.4h8.8c.8 0 1.4.6 1.4 1.4v14.6c0 .7-.6 1.3-1.4 1.3H7.6c-.8 0-1.4-.6-1.4-1.3V4.8c0-.8.6-1.4 1.4-1.4z"/><path d="M12 7.2v6.6M9.4 11.4l2.6 2.6 2.6-2.6M10.6 17.6h2.8" stroke-width="1.6"/>'
I['sign-in'] = '<path d="M13.6 4h4.6c.9 0 1.6.7 1.6 1.6v12.8c0 .9-.7 1.6-1.6 1.6h-4.6"/><path d="M3.8 12.1h10.4M10.6 8.4l3.7 3.7-3.7 3.7"/>'
I['sign-out'] = '<path d="M10.4 4H5.8c-.9 0-1.6.7-1.6 1.6v12.8c0 .9.7 1.6 1.6 1.6h4.6"/><path d="M9.6 12.1H20M16.4 8.4l3.7 3.7-3.7 3.7"/>'
I['user'] = '<path d="M12 3.8c2.1 0 3.7 1.7 3.7 3.8 0 2.2-1.6 3.9-3.7 3.9S8.3 9.8 8.3 7.6 9.9 3.8 12 3.8z"/><path d="M4.6 20.4c.4-3.9 3.6-6.4 7.4-6.4s7 2.5 7.4 6.4"/>'
I['users'] = '<path d="M9 4.6c1.8 0 3.2 1.4 3.2 3.3S10.8 11.2 9 11.2 5.8 9.8 5.8 7.9 7.2 4.6 9 4.6zM2.8 19.8c.3-3.4 3-5.6 6.2-5.6s5.9 2.2 6.2 5.6"/><path d="M15.4 5.2c1.5.2 2.6 1.4 2.6 3s-1.1 2.8-2.6 3M17.2 14.4c2.2.5 3.7 2.4 4 5" stroke-width="1.5"/>'
# --- sea and reef ---
I['ship'] = '<path d="M2.8 15.4c3.3 1 14 1.1 18.4-.4-.9 2.6-2.9 4.1-5.6 4.4-3 .3-6.3.3-9.3-.1-1.9-.3-3-1.8-3.5-3.9z"/><path d="M11.6 15.4V3.4M11.6 3.8c3.3 2.3 6 5.6 7.1 9.4-2.4.4-4.8.6-7.1.6M11.2 5.6c-2.6 2.5-4.1 5.1-4.6 8"/>'
I['anchor'] = '<circle cx="12" cy="5" r="1.8"/><path d="M12 6.8v13.6M8 10.2h8M4.6 13.2c.2 4 3.4 7.1 7.4 7.2 4 .1 7.2-3.1 7.4-7.2M3.6 14.6l1-1.6 1.7 1M20.4 14.6l-1-1.6-1.7 1"/>'
I['life-ring'] = '<path d="M12 3.4c4.8 0 8.6 3.8 8.6 8.6 0 4.7-3.8 8.6-8.6 8.6S3.4 16.7 3.4 12 7.2 3.4 12 3.4z"/><circle cx="12" cy="12" r="3.5"/><path d="M6 6l3.5 3.5M18 6l-3.5 3.5M6 18l3.5-3.5M18 18l-3.5-3.5" stroke-width="2.4"/>'
I['tint'] = '<path d="M12.1 3.4c2.2 3.4 5.6 6.8 5.6 10.6 0 3.3-2.6 6-5.8 6-3.1 0-5.7-2.7-5.6-6 .1-3.8 3.6-7.2 5.8-10.6z"/><path d="M9.4 14.6c.1 1.4 1 2.5 2.4 2.8" stroke-width="1.4"/>'
I['trash'] = '<path d="M4.4 6.6h15.2M9.4 6.4V4.6c0-.5.4-.9.9-.9h3.4c.5 0 .9.4.9.9v1.8M6.2 6.8l1 12.4c.1.8.7 1.3 1.5 1.3h6.6c.8 0 1.4-.5 1.5-1.3l1-12.4"/><path d="M10 10.4v6.4M14 10.4v6.4" stroke-width="1.5"/>'
I['paw'] = '<path d="M12 6.4c3.5 0 6 2.6 6 5.8s-2.6 5.4-6 5.4-6-2.3-6-5.4 2.6-5.8 6-5.8z"/><path d="M12 6.4c-.2-1.4.4-2.8 1.6-2.8s1.6 1.4 1 2.9M17.4 9.2l2.6-1.6M17.6 15.2l2.4 1.8M6.6 9.2L4 7.6M6.4 15.2L4 17M12 17.6v2.4M9.4 9.4l2.6 2 2.6-2M9.6 14.6l2.4-2.6 2.4 2.6" stroke-width="1.4"/>'
I['tree'] = '<path d="M12 3.4c2.4 0 3.8 1.2 4.4 2.6 2-.2 3.6 1 3.6 2.8s-1.6 3-3.4 3H7.4c-1.8 0-3.4-1.2-3.4-3s1.6-3 3.6-2.8C8.2 4.6 9.6 3.4 12 3.4z"/><path d="M12 11.8v3.4M12 15.2c-2.6 0-4.4 1.6-5.2 4.8M12 15.2c2.6 0 4.4 1.6 5.2 4.8M12 15.2c-.8 1.4-1.2 3-1.2 4.8M12 15.2c.8 1.4 1.2 3 1.2 4.8"/><path d="M3 20.4h18" stroke-width="1.4"/>'
I['recycle'] = '<path d="M7.4 9.2l2.4-4.2c.9-1.5 3.1-1.5 4 0l1.6 2.7M17.6 11.4l2.1 3.8c.8 1.5-.3 3.4-2 3.4h-3.4M9.6 18.6H6.2c-1.7 0-2.8-1.9-2-3.4l1.3-2.4"/><path d="M15.4 4.9l.6 2.8-2.8.6M16.4 16.6l-2.1 2 2.1 2M3.6 10.6l2 2.2 2.4-1.3" stroke-width="1.5"/>'
I['star'] = '<path d="M12 3.2c.9 2.6 1.4 4.6 2.7 5.6 1.4.9 3.9.6 6.4.9-2 1.6-3.8 2.8-4.2 4.4-.4 1.6.6 3.9 1.3 6.4-2.2-1.4-3.9-2.9-6.2-2.9-2.2 0-4 1.6-6.2 2.9.7-2.5 1.7-4.8 1.3-6.4-.4-1.6-2.2-2.8-4.2-4.4 2.5-.3 5-.1 6.4-.9 1.3-1 1.8-3 2.7-5.6z"/><circle cx="12" cy="11.6" r=".8" fill="#000" stroke="none"/><circle cx="12" cy="7.6" r=".6" fill="#000" stroke="none"/><circle cx="15.4" cy="10.4" r=".6" fill="#000" stroke="none"/><circle cx="8.6" cy="10.4" r=".6" fill="#000" stroke="none"/>'
I['certificate'] = '<path d="M12 3.4c3.6 0 6.4 2.8 6.4 6.3S15.6 16 12 16s-6.4-2.8-6.4-6.3S8.4 3.4 12 3.4z"/><path d="M8.6 15l-1.4 6 2.8-1.4 2 2 1-5.6M15.4 15l1.4 6-2.8-1.4" stroke-width="1.5"/><path d="M9.4 9.8l1.8 1.8 3.6-3.8" stroke-width="1.5"/>'
I['compass'] = '<path d="M12 3.4c4.8 0 8.6 3.8 8.6 8.6s-3.8 8.6-8.6 8.6-8.6-3.9-8.6-8.6S7.2 3.4 12 3.4z"/><path d="M15.6 8.4l-2.1 5.1-5.1 2.1 2.1-5.1z" stroke-width="1.5"/>'
I['magic'] = '<path d="M4 20l9.6-9.6M12.2 9l2.8 2.8"/><path d="M17 3.4l.7 2 2 .7-2 .7-.7 2-.7-2-2-.7 2-.7zM8.4 3.6l.4 1.2 1.2.4-1.2.4-.4 1.2-.4-1.2L6.8 5.2 8 4.8zM19.4 12.6l.4 1.2 1.2.4-1.2.4-.4 1.2-.4-1.2-1.2-.4 1.2-.4z" stroke-width="1.4"/>'
I['medkit'] = '<path d="M4.4 7.6h15.2c.6 0 1 .4 1 1v10.2c0 .6-.4 1-1 1H4.4c-.6 0-1-.4-1-1V8.6c0-.6.4-1 1-1zM9 7.4V5.2c0-.5.4-.9.9-.9h4.2c.5 0 .9.4.9.9v2.2"/><path d="M12 10.6v6.4M8.8 13.8h6.4" stroke-width="1.7"/>'
I['map-o'] = '<path d="M3.6 6.4l5.2-2.4 6.4 2.4 5.2-2.4v13.6l-5.2 2.4-6.4-2.4-5.2 2.4z"/><path d="M8.8 4v13.6M15.2 6.4V20" stroke-width="1.4"/>'
I['map-signs'] = '<path d="M12 3.4v17.2M12 5.4h6.2l2 2-2 2H12M12 11.6H5.8l-2 2 2 2H12M8.6 20.6h6.8"/>'
I['location-arrow'] = '<path d="M20.4 3.6L3.8 10.8l7.2 2.2 2.2 7.2z"/>'
I['crosshairs'] = '<circle cx="12" cy="12" r="7.4"/><path d="M12 2.6v4M12 17.4v4M2.6 12h4M17.4 12h4"/><circle cx="12" cy="12" r="1.2" fill="#000" stroke="none"/>'
I['eye'] = '<path d="M2.6 12.2c2.1-4 5.6-6.4 9.4-6.4s7.3 2.4 9.4 6.2c-2.1 3.9-5.6 6.2-9.4 6.2s-7.3-2.2-9.4-6z"/><circle cx="12" cy="12" r="3"/>'
I['key'] = '<circle cx="7.6" cy="15.6" r="3.8"/><path d="M10.4 12.8l9-9M16.2 7l2.4 2.4M13.8 9.4l1.6 1.6"/>'
I['flag'] = '<path d="M5.4 21V3.6M5.6 4.4c2.4-1.4 4.8-.6 7 .4s4.6 1.6 6.8.2v8.4c-2.2 1.4-4.6.8-6.8-.2s-4.6-1.8-7-.4"/>'
I['database'] = '<path d="M4.6 6.2c0-1.5 3.3-2.6 7.4-2.6s7.4 1.1 7.4 2.6-3.3 2.6-7.4 2.6-7.4-1.1-7.4-2.6zM4.6 6.2v11.6c0 1.5 3.3 2.6 7.4 2.6s7.4-1.1 7.4-2.6V6.2M4.6 12c0 1.5 3.3 2.6 7.4 2.6s7.4-1.1 7.4-2.6"/>'
I['bell-o'] = '<path d="M6.2 16.6c1-1.4 1-3.2 1-5.2 0-2.8 2-5 4.8-5s4.8 2.2 4.8 5c0 2 0 3.8 1 5.2zM4.6 16.8h14.8M10.2 19.6c.4.8 1 1.1 1.8 1.1s1.4-.3 1.8-1.1M12 3.4v2.8"/>'
I['external-link'] = '<path d="M17.6 13.6v4.8c0 .9-.7 1.6-1.6 1.6H5.6c-.9 0-1.6-.7-1.6-1.6V8c0-.9.7-1.6 1.6-1.6h4.8M14 4h6v6M20 4l-9 9"/>'
I['refresh'] = '<path d="M19.6 11.4c-.2-4-3.6-7.2-7.6-7.2-2.6 0-4.8 1.3-6.2 3.2M4.4 12.6c.2 4 3.6 7.2 7.6 7.2 2.6 0 4.8-1.3 6.2-3.2"/><path d="M5.2 3.8l.6 3.8 3.8-.6M18.8 20.2l-.6-3.8-3.8.6" stroke-width="1.5"/>'
I['random'] = '<path d="M3.6 7.2h3.6c4.4 0 5.4 9.6 9.8 9.6h3.4M3.6 16.8h3.6c1.6 0 2.6-1.2 3.4-2.6M13.6 9.8c.8-1.4 1.8-2.6 3.4-2.6h3.4M17.8 4.6l2.6 2.6-2.6 2.6M17.8 14.2l2.6 2.6-2.6 2.6"/>'
I['sliders'] = '<path d="M5 3.6v16.8M12 3.6v16.8M19 3.6v16.8"/><path d="M3 14.6h4M10 8.4h4M17 15.8h4" stroke-width="2.4"/>'
I['minus'] = '<path d="M5 12.2c4.6-.4 9.4-.4 14 0"/>'
# --- status ---
I['check'] = '<path d="M4.4 12.8c1.6 1.4 3 3 4.4 4.8 2.8-4.6 6.4-8.6 10.8-11.6"/>'
I['check-circle'] = '<path d="M12 3.4c4.8 0 8.6 3.8 8.6 8.6s-3.8 8.6-8.6 8.6-8.6-3.9-8.6-8.6S7.2 3.4 12 3.4z"/><path d="M8 12.4c1 .8 1.8 1.8 2.6 2.8 1.6-2.6 3.4-4.6 5.6-6.2" stroke-width="1.8"/>'
I['ban'] = '<path d="M12 3.4c4.8 0 8.6 3.8 8.6 8.6s-3.8 8.6-8.6 8.6-8.6-3.9-8.6-8.6S7.2 3.4 12 3.4zM5.9 5.9l12.2 12.2"/>'
I['exclamation-triangle'] = '<path d="M11.1 4.2c.4-.7 1.4-.7 1.8 0l8 14.2c.4.7-.1 1.6-.9 1.6H4c-.8 0-1.3-.9-.9-1.6z"/><path d="M12 9.4l-.1 4.6"/><circle cx="12" cy="16.8" r="1" fill="#000" stroke="none"/>'
I['exclamation-circle'] = '<path d="M12 3.4c4.8 0 8.6 3.8 8.6 8.6s-3.8 8.6-8.6 8.6-8.6-3.9-8.6-8.6S7.2 3.4 12 3.4z"/><path d="M12 7.6v5.4"/><circle cx="12" cy="16.2" r="1" fill="#000" stroke="none"/>'
I['info-circle'] = '<path d="M12 3.4c4.8 0 8.6 3.8 8.6 8.6s-3.8 8.6-8.6 8.6-8.6-3.9-8.6-8.6S7.2 3.4 12 3.4z"/><path d="M12 11v5.6M10.4 16.8h3.4"/><circle cx="12" cy="7.8" r="1" fill="#000" stroke="none"/>'
I['thermometer-half'] = '<path d="M10 14.4V5.2c0-1.1.9-2 2-2s2 .9 2 2v9.2c1.3.7 2.1 2 2.1 3.5 0 2.3-1.8 4.1-4.1 4.1s-4.1-1.8-4.1-4.1c0-1.5.8-2.8 2.1-3.5z"/><path d="M12 17.8V10" stroke-width="2.4"/><path d="M15.8 6.4h2M15.8 9.4h2" stroke-width="1.4"/>'
I['clock-o'] = '<path d="M12 3.4c4.8 0 8.6 3.8 8.6 8.6s-3.8 8.6-8.6 8.6-8.6-3.9-8.6-8.6S7.2 3.4 12 3.4z"/><path d="M12 7.4V12l3.2 2"/>'
I['calendar'] = '<path d="M4.4 6h15.2c.5 0 .9.4.9.9v12.4c0 .5-.4.9-.9.9H4.4c-.5 0-.9-.4-.9-.9V6.9c0-.5.4-.9.9-.9zM3.6 10.2h16.8M8 3.6v4M16 3.6v4"/>'
I['calendar-check-o'] = I['calendar'] + '<path d="M8.8 15.2l2.2 2 4-4.2" stroke-width="1.6"/>'
I['hourglass-half'] = I['history']
I['arrow-right'] = '<path d="M3.8 12.2c5.2-.4 10.4-.4 15.6 0M13.8 6.6l5.6 5.6-5.6 5.4"/>'
I['arrow-up'] = '<path d="M12 20.2V4.6M6.4 10.2L12 4.6l5.6 5.6"/>'
I['arrow-down'] = '<path d="M12 3.8v15.6M6.4 13.8l5.6 5.6 5.6-5.6"/>'
I['arrow-circle-right'] = '<path d="M12 3.4c4.8 0 8.6 3.8 8.6 8.6s-3.8 8.6-8.6 8.6-8.6-3.9-8.6-8.6S7.2 3.4 12 3.4z"/><path d="M7.6 12h8.4M12.8 8.6L16.2 12l-3.4 3.4" stroke-width="1.7"/>'
I['share-alt'] = '<circle cx="17.6" cy="5.6" r="2.4"/><circle cx="6.4" cy="12" r="2.4"/><circle cx="17.6" cy="18.4" r="2.4"/><path d="M8.6 10.8l6.8-4M8.6 13.2l6.8 4"/>'
I['paper-plane'] = '<path d="M20.6 3.4L3.4 10.6l6.4 2.6 2.6 6.6zM20.6 3.4l-10.8 9.8"/>'
I['play'] = '<path d="M7.4 4.6c4.2 2.2 8.2 4.6 11.8 7.4-3.6 2.8-7.6 5.2-11.8 7.4z"/>'
I['pause'] = '<path d="M8.6 5v14M15.4 5v14" stroke-width="2.6"/>'
I['cloud'] = '<path d="M7 18.6c-2.2 0-3.8-1.6-3.8-3.6 0-1.9 1.4-3.4 3.2-3.6.4-3 2.9-5.2 5.8-5.2 2.6 0 4.8 1.7 5.5 4.1 2 .2 3.4 1.9 3.3 3.9-.1 2.4-1.9 4.4-4.4 4.4z"/>'
for alias, src in {'warning':'exclamation-triangle','thermometer-full':'thermometer-half','thermometer-three-quarters':'thermometer-half','star-o':'star'}.items():
    I[alias] = I[src]

def wash(inner):
    """Riso-style wash: the icon's first closed shape, filled at low opacity and shifted, under the ink."""
    m = re.match(r'<path d="([^"]+?z)"', inner)
    if not m:
        m2 = re.match(r'<circle cx="([\d.]+)" cy="([\d.]+)" r="([\d.]+)"/>', inner)
        if not m2:
            return inner
        cx, cy, r = m2.groups()
        return f'<circle cx="{float(cx)+1.3}" cy="{float(cy)+1.5}" r="{r}" fill="#000" fill-opacity=".28" stroke="none"/>' + inner
    return f'<path d="{m.group(1)}" transform="translate(1.3 1.5)" fill="#000" fill-opacity=".28" stroke="none"/>' + inner

def uri(inner):
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#000" '
           'stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">'
           '<filter id="i" x="-10%" y="-10%" width="120%" height="120%"><feTurbulence type="fractalNoise" baseFrequency=".28" numOctaves="1" seed="4"/>'
           '<feDisplacementMap in="SourceGraphic" scale="0.9"/></filter><g filter="url(#i)">' + wash(inner) + '</g></svg>')
    return 'url("data:image/svg+xml,' + urllib.parse.quote(svg, safe=" =:/,.-'") + '")'

def css():
    out = ["/* ---- ReefWatch ink icons: hand-drawn line icons that replace the Font APEX glyphs.",
           "   Generated by design/icons.py; each glyph is a CSS mask, so it takes the text colour. ---- */",
           ".rw-ico::before, " + ", ".join(f".fa-{k}::before" for k in sorted(I)) + " {",
           "  content: \"\" !important; display: inline-block; width: 1em; height: 1em; vertical-align: -.125em;",
           "  background-color: currentColor; -webkit-mask: var(--rw-i) center / contain no-repeat; mask: var(--rw-i) center / contain no-repeat; font-family: inherit !important; }"]
    for k in sorted(I):
        out.append(f".fa-{k} {{ --rw-i: {uri(I[k])}; }}")
    out.append(f":root {{ --rw-i-trophy: {uri(I['trophy'])}; }}")
    return "\n".join(out) + "\n"

if __name__ == '__main__':
    d = os.path.dirname(os.path.abspath(__file__))
    open(os.path.join(d, 'icons.css'), 'w').write(css())
    cells = "".join(f'<div><span class="fa fa-{k}"></span><small>{k}</small></div>' for k in sorted(I))
    open(os.path.join(d, 'icons_preview.html'), 'w').write(
        '<!doctype html><meta charset="utf-8"><style>' + css() +
        'body{background:#F4EEE2;color:#10242B;font:12px system-ui;display:grid;grid-template-columns:repeat(8,1fr);gap:14px;padding:20px}'
        'div{display:flex;flex-direction:column;align-items:center;gap:6px}span{font-size:44px}</style>' + cells)
    print(len(I), 'icons')
