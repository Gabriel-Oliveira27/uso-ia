import QtQuick
import QtTest
import "../plasmoide/contents/ui"
Item { id: r; width: 400; height: 240
    property real n: Date.now()/1000; property bool ab: false; property int toques: 0; property real larg: 328
    property var d: ({})
    Completo { id: c; focus: true; dados: r.d; agora: r.n; naMesa: true; aberto: r.ab; width: r.larg; height: implicitHeight; onAlternar: { r.toques++; r.ab = !r.ab } }
    TestCase { name: "uso"; when: windowShown
        function dados(a) { return {claude:{cinco_horas:{usado:a,renova:r.n+5000},semana:{usado:30,renova:r.n+300000},atualizado:r.n},codex:{cinco_horas:{usado:null,renova:r.n-5},semana:{usado:6,renova:r.n+500000},atualizado:r.n-30000}} }
        function roscas(i) { var v=[]; for (var k=0;k<i.children.length;k++){ var f=i.children[k]; if (f.preenchido!==undefined) v.push(f); v=v.concat(roscas(f)) } return v }
        function test_1_chegada() { var q=roscas(c); compare(q.length,4); compare(q[0].pronta,false); r.d=dados(9); wait(60); verify(q[0].preenchido<9); tryCompare(q[0],"preenchido",9,1500); tryCompare(q[1],"preenchido",30,1500); compare(q[2].lida,false); compare(q[3].velha,true); compare(q[0].scale,1) }
        function test_2_clique() { var f=c.alturaFechada, a=c.alturaAberta; verify(a>f*2); compare(c.implicitHeight,f); mouseClick(c,60,30); compare(r.ab,true); wait(100); verify(c.p>0&&c.p<1); compare(c.implicitHeight,a); tryCompare(c,"p",1,900); mouseClick(c,300,150); compare(r.ab,false); compare(c.implicitHeight,a); tryCompare(c,"p",0,900); compare(c.implicitHeight,f) }
        function test_3_interrompe() { r.toques=0; mouseClick(c,60,30); wait(420); mouseClick(c,60,30); wait(120); var m=c.p; verify(m>0&&m<1); r.ab=true; wait(30); verify(c.p<=1&&c.p>0); tryCompare(c,"p",1,900); r.ab=false; tryCompare(c,"p",0,900) }
        function test_4_teclado() { c.children[0].forceActiveFocus(); keyClick(Qt.Key_Space); compare(r.ab,true); keyClick(Qt.Key_Return); compare(r.ab,false); keyClick(Qt.Key_Enter); compare(r.ab,true); r.ab=false; tryCompare(c,"p",0,900) }
        function test_5_valor() { var q=roscas(c); r.d=dados(9.3); wait(90); compare(q[0].scale,1); r.d=dados(40); wait(120); verify(q[0].scale>1); tryCompare(q[0],"preenchido",40,1200); tryCompare(q[0],"scale",1,800) }
        function test_6_larguras() {
            compare(c.colunas,2); r.larg=c.larguraMinima; compare(c.colunas,1); compare(c.fileiras,2);
            [false,true].forEach(function(ab){ r.ab=ab; tryCompare(c,"p",ab?1:0,900); for (var l=c.larguraMinima; l<=c.larguraMaxima; l+=3) { r.larg=l; semSobra(l) } })
            r.ab=false; r.larg=328; tryCompare(c,"p",0,900) }
        function semSobra(l) { var q=roscas(c); q.forEach(function(x){ var a=x.mapToItem(c,0,0); verify(a.x>=0&&a.x+x.width<=c.largura,"rosca fora em "+l); verify(a.y>=0&&a.y+x.height<=c.implicitHeight,"rosca abaixo em "+l) }); for (var i=0;i<q.length;i++) for (var k=i+1;k<q.length;k++) { var m=q[i].mapToItem(c,0,0), n=q[k].mapToItem(c,0,0); verify(m.x+q[i].width<=n.x||n.x+q[k].width<=m.x||m.y+q[i].height<=n.y||n.y+q[k].height<=m.y,"roscas juntas em "+l) } }
        function test_7_um_servico() { var d=dados(9); r.d={claude:d.claude,codex:{cinco_horas:null,semana:null,atualizado:null}}; compare(c.quantos,1); compare(roscas(c).length,2); compare(c.colunas,1); r.d={}; compare(c.quantos,2); r.d=dados(9) }
        function test_8_nao_recria() { var a=roscas(c)[0]; tryCompare(a,"preenchido",9,1500); r.d=dados(9); verify(roscas(c)[0]===a); compare(a.preenchido,9) }
    }
}
