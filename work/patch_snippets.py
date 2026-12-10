#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Хирургические правки: сцены 0-7, 18, 19 (design+hx), ActorEvents_42 (step), синхронизация list.xml."""
import re, html
import xml.etree.ElementTree as ET

DESIGN = 'snippets'
HX = '.cache/behavior-hx'


def custom_code_el(code):
    e = ET.Element('custom-code', {'comment': 'false', 'x': '26', 'y': '40'})
    i = ET.SubElement(e, 'int', {'id': '0', 'val': code})
    return e


def replace_draw_body(root, code):
    for g in root.findall('group'):
        for e in g.findall('draw'):
            body = e.find('group')
            for ch in list(body):
                body.remove(ch)
            body.append(custom_code_el(code))


def set_region_target(root, target):
    for e in root.iter('scene-change-color'):
        e.find('scene').set('eid', str(target))


def add_init_group(root, code, eid=8):
    g1 = ET.SubElement(root, 'group', {'eventID': str(eid), 'id': '0'})
    init = ET.SubElement(g1, 'init', {'comment': 'false', 'x': '15', 'y': '15'})
    body = ET.SubElement(init, 'group', {'eventID': str(eid), 'id': '-1'})
    body.append(custom_code_el(code))
    ET.SubElement(root, 'group', {'eventID': str(eid), 'id': '-1'})


def load_design(n):
    return ET.parse(f'{DESIGN}/SceneEvents_{n}.design')


def save_design(tree, n):
    tree.write(f'{DESIGN}/SceneEvents_{n}.design', encoding='UTF-8', xml_declaration=True)


def draw_hx(code):
    return ('''\t\t/* ========================= When Drawing ========================= */
\t\taddWhenDrawingListener(null, function(g:G, x:Float, y:Float, list:Array<Dynamic>):Void
\t\t{
\t\t\tif(wrapper.enabled)
\t\t\t{
\t\t\t\t%s
\t\t\t}
\t\t});''' % code)


def replace_draw_hx(path, code):
    data = open(path, encoding='utf-8').read()
    pat = re.compile(r'/\* =+ When Drawing =+ \*/\s*\n\s*addWhenDrawingListener.*?\n\t\t\}\);', re.S)
    assert pat.search(data), path
    data = pat.sub(draw_hx(code).replace('\\', '\\\\'), data)
    open(path, 'w', encoding='utf-8').write(data)


def prepend_init_hx(path, code):
    data = open(path, encoding='utf-8').read()
    marker = 'override public function init()\n\t{\n'
    assert marker in data, path
    data = data.replace(marker, marker + '\t\t' + code + '\n\t\t\n', 1)
    open(path, 'w', encoding='utf-8').write(data)


def draw_code(label):
    return 'scripts.Design_200_200_BossLib.drawAll(g, "%s");' % label


# ===== сцены 0-7: draw + правки регионов + init =====
labels = {0: 'Level 1 / 18', 1: 'Level 2 / 18', 2: 'Level 3 / 18', 3: 'Level 4 / 18',
          4: 'Level 5 / 18', 5: 'Level 6 / 18', 6: 'Level 7 / 18', 7: 'Level 8 / 18'}
inits = {
    6: 'if (scripts.Design_200_200_BossLib.ga("timerOn") > 0.5) scripts.Design_200_200_BossLib.sa("escapeTimer", 60);',
    7: 'scripts.Design_200_200_BossLib.sa("timerOn", 0);',
}
for n, label in labels.items():
    tree = load_design(n)
    root = tree.getroot()
    replace_draw_body(root, draw_code(label))
    if n == 3:
        set_region_target(root, 15)
    if n == 5:
        set_region_target(root, 14)
    if n in inits:
        add_init_group(root, inits[n])
    save_design(tree, n)

    p = f'{HX}/SceneEvents_{n}.hx'
    replace_draw_hx(p, draw_code(label))
    if n == 3:
        d = open(p, encoding='utf-8').read()
        d = d.replace('scenes.get(4)', 'scenes.get(15)')
        open(p, 'w', encoding='utf-8').write(d)
    if n == 5:
        d = open(p, encoding='utf-8').read()
        d = d.replace('scenes.get(6)', 'scenes.get(14)')
        open(p, 'w', encoding='utf-8').write(d)
    if n in inits:
        prepend_init_hx(p, inits[n])
print('Сцены 0-7 обновлены')

# ===== SceneEvents_18 (меню) =====
menu_code = ('scripts.Design_200_200_BossLib.drawText(g, "SUPER FAKE", 276, 108);\n'
             'scripts.Design_200_200_BossLib.drawText(g, "MARIO BROS", 278, 132);\n'
             'scripts.Design_200_200_BossLib.drawText(g, "An 18-Level Platform Adventure", 216, 186);\n'
             'scripts.Design_200_200_BossLib.drawText(g, "Arrow keys - move     Up - jump", 222, 248);\n'
             'scripts.Design_200_200_BossLib.drawText(g, "Stomp enemies from above!", 242, 272);\n'
             'scripts.Design_200_200_BossLib.drawText(g, "Press any key or click to start!", 222, 340);')
menu_init = ('scripts.Design_200_200_BossLib.sa("lives", 3);\n'
             'scripts.Design_200_200_BossLib.sa("coins", 0);\n'
             'scripts.Design_200_200_BossLib.sa("frozen", 0);\n'
             'scripts.Design_200_200_BossLib.sa("dialogOn", 0);\n'
             'scripts.Design_200_200_BossLib.sa("bossFight", 0);\n'
             'scripts.Design_200_200_BossLib.sa("bossHP", 0);\n'
             'scripts.Design_200_200_BossLib.sa("bossMaxHP", 0);\n'
             'scripts.Design_200_200_BossLib.sa("timerOn", 0);\n'
             'scripts.Design_200_200_BossLib.sa("escapeTimer", 0);\n'
             'scripts.Design_200_200_BossLib.sa("hasFireball", 0);\n'
             'scripts.Design_200_200_BossLib.sa("whiteFlash", 0);\n'
             'scripts.Design_200_200_BossLib.sa("xPhase", 0);\n'
             'scripts.Design_200_200_BossLib.sa("xSpam", 0);')
tree = load_design(18)
root = tree.getroot()
replace_draw_body(root, menu_code)
# init: заменить тело на menu_init
for g in root.findall('group'):
    for e in g.findall('init'):
        body = e.find('group')
        for ch in list(body):
            body.remove(ch)
        body.append(custom_code_el(menu_init))
save_design(tree, 18)

# ===== SceneEvents_19 (You Win) =====
win_code = ('scripts.Design_200_200_BossLib.drawText(g, "YOU WIN!", 280, 132);\n'
            'scripts.Design_200_200_BossLib.drawText(g, "18 levels cleared!", 254, 172);\n'
            'scripts.Design_200_200_BossLib.drawText(g, "Lives left: " + Std.string(Std.int(scripts.Design_200_200_BossLib.ga("lives"))), 258, 212);\n'
            'scripts.Design_200_200_BossLib.drawText(g, "Press any key to return to menu", 222, 300);')
tree = load_design(19)
root = tree.getroot()
replace_draw_body(root, win_code)
save_design(tree, 19)
print('Меню и You Win обновлены')

# ===== .hx для 18 и 19 =====
hx_tpl = open('/tmp/hx_header.txt', encoding='utf-8').read() + '''
class SceneEvents_18 extends SceneScript
{
	
	public function new(dummy:Int, dummy2:Engine)
	{
		super();
		
	}
	
	override public function init()
	{
%s
	}
	
	override public function forwardMessage(msg:String)
	{
		
	}
}
'''
key_listener = '''		/* ===================== Any Key Pressed ====================== */
		addAnyKeyPressedListener(function(event:Dynamic, list:Array<Dynamic>):Void
		{
			if(wrapper.enabled)
			{
				switchScene(GameModel.get().scenes.get(0).getID(), createFadeOut(1, Utils.getColorRGB(0,0,0)), createFadeIn(1, Utils.getColorRGB(0,0,0)));
			}
		});
		
		/* ===================== Mouse Clicked ====================== */
		addMousePressedListener(function(list:Array<Dynamic>):Void
		{
			if(wrapper.enabled)
			{
				switchScene(GameModel.get().scenes.get(0).getID(), createFadeOut(1, Utils.getColorRGB(0,0,0)), createFadeIn(1, Utils.getColorRGB(0,0,0)));
			}
		});
		'''
init18 = menu_init.replace('scripts.Design_200_200_BossLib.', 'scripts.Design_200_200_BossLib.')
init18_body = '\n\t\t'.join(l for l in init18.strip().split('\n')) + '\n\t\t\n'
draw18 = '\t\t' + '\n\t\t'.join(menu_code.split('\n')) + '\n\t\t\n'
body18 = init18_body + draw18 + key_listener
open(f'{HX}/SceneEvents_18.hx', 'w', encoding='utf-8').write(hx_tpl % body18)

hx_tpl19 = hx_tpl.replace('class SceneEvents_18', 'class SceneEvents_19')
key_listener19 = key_listener.replace('scenes.get(0)', 'scenes.get(18)')
draw19 = '\t\t' + '\n\t\t'.join(win_code.split('\n')) + '\n\t\t\n'
body19 = draw19 + key_listener19
open(f'{HX}/SceneEvents_19.hx', 'w', encoding='utf-8').write(hx_tpl19 % body19)
print('hx для 18/19 записаны')

# ===== ActorEvents_42: добавить step (eventID 4) =====
tree = ET.parse(f'{DESIGN}/ActorEvents_42.design')
root = tree.getroot()
step_code = 'scripts.Design_200_200_BossLib.tick(elapsedTime);\nscripts.Design_200_200_BossLib.playerTick(actor, elapsedTime);'
g1 = ET.SubElement(root, 'group', {'eventID': '4', 'id': '0'})
st = ET.SubElement(g1, 'step', {'comment': 'false', 'x': '15', 'y': '15'})
body = ET.SubElement(st, 'group', {'eventID': '4', 'id': '-1'})
body.append(custom_code_el(step_code))
ET.SubElement(root, 'group', {'eventID': '4', 'id': '-1'})
tree.write(f'{DESIGN}/ActorEvents_42.design', encoding='UTF-8', xml_declaration=True)

p = f'{HX}/ActorEvents_42.hx'
data = open(p, encoding='utf-8').read()
step_listener = '''		/* =========================== When Updating =========================== */
		addWhenUpdatedListener(null, function(elapsedTime:Float, list:Array<Dynamic>):Void
		{
			if(wrapper.enabled)
			{
				scripts.Design_200_200_BossLib.tick(elapsedTime);
				scripts.Design_200_200_BossLib.playerTick(actor, elapsedTime);
			}
		});
'''
# вставить перед закрывающей скобкой init(): найти последний "\t\t});\n\t}" и вставить после него... проще: перед "\n\t}\n\t\n\toverride public function forwardMessage"
marker = '\n\t}\n\t\n\toverride public function forwardMessage'
assert marker in data
data = data.replace(marker, '\n\t\t\n' + step_listener + marker, 1)
open(p, 'w', encoding='utf-8').write(data)
print('ActorEvents_42: step добавлен')
