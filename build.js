var fs = require('fs');
var path = require('path');
var src = path.join(__dirname, 'src', 'vidrift', 'index.js');
var destDir = path.join(__dirname, 'providers');
fs.mkdirSync(destDir, { recursive: true });
fs.copyFileSync(src, path.join(destDir, 'vidrift.js'));
console.log('Built providers/vidrift.js');
