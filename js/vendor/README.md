# Vendored libraries

`three-expo.js`: the parts of three.js r0.187.0 (MIT, © three.js authors) that
`js/expo3d.js` uses, plus OrbitControls, bundled into one ES module with esbuild:

    npm i three@0.187.0 esbuild
    # entry.js: export { ...the THREE.* names used in js/expo3d.js } from 'three';
    #           export { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
    npx esbuild entry.js --bundle --format=esm --minify --legal-comments=inline --outfile=js/vendor/three-expo.js

Rebuild it when js/expo3d.js starts using another three.js class.
