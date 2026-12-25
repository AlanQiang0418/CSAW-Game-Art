from pathlib import Path
import base64,subprocess,json
root=Path(__file__).resolve().parent
assets=['data:model/gltf-binary;base64,'+base64.b64encode((root.parent/'models'/('CSAW_'+n+'_Cover.glb')).read_bytes()).decode()for n in ('12','13')]
code=subprocess.check_output(['npx','--no-install','esbuild','--loader=js','--minify','--bundle','--legal-comments=inline','--sourcefile=compare.js'],input=(root/'src/compare.js').read_bytes(),cwd=root).decode()
html=(root/'src/template.html').read_text().replace('__SOURCE__','window.lightFiles='+json.dumps(assets)+';'+code.replace('</script','<\\/script'))
(root/'compare.html').write_text(html)
