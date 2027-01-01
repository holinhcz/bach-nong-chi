(() => {
 const get = id => document.getElementById(id)
 const dlg = get('pairs')
 let items, pos
 function display(svg,url,frame){
   const [x,y,w,h,iw,ih] = frame
   const ns = 'http://www.w3.org/2000/svg'
   svg.setAttribute('viewBox','0 0 '+w+' '+h)
   const cut = document.createElementNS(ns,'svg')
   cut.setAttribute('width',w)
   cut.setAttribute('height',h)
   cut.setAttribute('overflow','hidden')
   const image = document.createElementNS(ns,'image')
   for(const [key,value] of Object.entries({x:-x,y:-y,width:iw,height:ih,href:url})) image.setAttribute(key,value)
   cut.appendChild(image)
   svg.replaceChildren(cut)
 }
 function show(index){
   pos = (index+items.length)%items.length
   const it = items[pos]
   get('pairTitle').textContent = it.id+' · '+it.title
   display(get('drawing'),'concept.png?v=cinn3',it.ref)
   display(get('finished'),it.images[1],it.box)
 }
 get('refOpen').onclick = async () => {
   items ??= await fetch('pieces.json?v=cinn3').then(r=>r.json())
   let id = new URL(location.href).searchParams.get('mon')
   show(Math.max(0,items.findIndex(x=>x.id===id)))
   dlg.showModal()
 }
 get('pairBack').onclick = () => show(pos-1)
 get('pairNext').onclick = () => show(pos+1)
 dlg.addEventListener('keydown',e=>{
   if(['ArrowLeft','ArrowRight'].includes(e.key)){
     e.stopPropagation()
     e.preventDefault()
     show(pos+(e.key==='ArrowRight'?1:-1))
   }
 })
 dlg.addEventListener('click',e=>{
   if(e.target===dlg && e.target.getBoundingClientRect().top>e.clientY) dlg.close()
 })
})()
