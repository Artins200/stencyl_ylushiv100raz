#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Генератор новых/переписанных сниппетов: сцены 8-16, Projectiles, BreakableWall, BossEvents."""
import html, os, sys

HEADER = open('/tmp/hx_header.txt', encoding='utf-8').read()
DESIGN_DIR = 'snippets'
HX_DIR = '.cache/behavior-hx'


def ev_region(region_id, actortype_eid, code):
    return ('<event-type-region comment="false" x="15" y="15">\n'
            '        <group eventID="%%d" id="-1">\n'
            '            <custom-code comment="false" x="26" y="40">\n'
            '                <int id="0" val="%s"/>\n'
            '            </custom-code>\n'
            '        </group>\n'
            '        <int id="0" val="0"/>\n'
            '        <REGION eid="%d" id="1"/>\n'
            '        <actortype eid="%d" id="2"/>\n'
            '    </event-type-region>' % (html.escape(code.strip(), quote=True), region_id, actortype_eid))


def ev_draw(code):
    return ('<draw comment="false" x="15" y="15">\n'
            '        <group eventID="%%d" id="-1">\n'
            '            <custom-code comment="false" x="26" y="40">\n'
            '                <int id="0" val="%s"/>\n'
            '            </custom-code>\n'
            '        </group>\n'
            '    </draw>' % html.escape(code.strip(), quote=True))


def ev_init(code):
    return ('<init comment="false" x="15" y="15">\n'
            '        <group eventID="%%d" id="-1">\n'
            '            <custom-code comment="false" x="26" y="40">\n'
            '                <int id="0" val="%s"/>\n'
            '            </custom-code>\n'
            '        </group>\n'
            '    </init>' % html.escape(code.strip(), quote=True))


def ev_step(code):
    return ('<step comment="false" x="15" y="15">\n'
            '        <group eventID="%%d" id="-1">\n'
            '            <custom-code comment="false" x="26" y="40">\n'
            '                <int id="0" val="%s"/>\n'
            '            </custom-code>\n'
            '        </group>\n'
            '    </step>' % html.escape(code.strip(), quote=True))


def ev_collide(code):
    return ('<collide comment="false" x="15" y="15">\n'
            '        <group eventID="%%d" id="-1">\n'
            '            <custom-code comment="false" x="26" y="40">\n'
            '                <int id="0" val="%s"/>\n'
            '            </custom-code>\n'
            '        </group>\n'
            '    </collide>' % html.escape(code.strip(), quote=True))


def ev_custom(name, code):
    return ('<event-custom comment="false" x="15" y="15">\n'
            '        <group eventID="%%d" id="-1">\n'
            '            <custom-code comment="false" x="26" y="40">\n'
            '                <int id="0" val="%s"/>\n'
            '            </custom-code>\n'
            '        </group>\n'
            '        <int id="0" val="%s"/>\n'
            '    </event-custom>' % (html.escape(code.strip(), quote=True), html.escape(name, quote=True)))


def make_design(events):
    """events: list of (eventID, xml_template with %d for eventID)"""
    parts = []
    for eid, tpl in events:
        parts.append('    <group eventID="%d" id="0">\n        %s\n    </group>\n'
                     '    <group eventID="%d" id="-1"/>\n' % (eid, tpl % eid, eid))
    return ('<?xml version="1.0" encoding="UTF-8" standalone="no"?>\n<groups>\n' + ''.join(parts) + '</groups>\n')


def hx_region(region_id, actortype_eid, code):
    return ('''		/* ========================= Actor of Type ========================= */
		addActorEntersRegionListener(getRegion(%d), function(a:Actor, list:Array<Dynamic>):Void
		{
			if(wrapper.enabled && sameAsAny(getActorType(%d),a.getType(),a.getGroup()))
			{
%s
			}
		});
''' % (region_id, actortype_eid, indent(code, 4)))


def hx_draw(code):
    return ('''		/* ========================= When Drawing ========================= */
		addWhenDrawingListener(null, function(g:G, x:Float, y:Float, list:Array<Dynamic>):Void
		{
			if(wrapper.enabled)
			{
%s
			}
		});
''' % indent(code, 4))


def hx_step(code):
    return ('''		/* =========================== When Updating =========================== */
		addWhenUpdatedListener(null, function(elapsedTime:Float, list:Array<Dynamic>):Void
		{
			if(wrapper.enabled)
			{
%s
			}
		});
''' % indent(code, 4))


def hx_collide(code):
    return ('''		/* ========================= Something Else ========================= */
		addCollisionListener(actor, function(event:Collision, list:Array<Dynamic>):Void
		{
			if(wrapper.enabled)
			{
%s
			}
		});
''' % indent(code, 4))


def hx_custom(name, code):
    return ('\tpublic function _customEvent_%s():Void\n\t{\n%s\n\t}\n\t\n'
            % (name, indent(code, 2)))


def indent(code, n):
    pad = '\t' * n
    return '\n'.join(pad + ln if ln.strip() else ln for ln in code.strip().split('\n'))


def make_scene_hx(classname, init_code, extra_methods=''):
    return HEADER + '''
class %s extends SceneScript
{
	
	public function new(dummy:Int, dummy2:Engine)
	{
		super();
		
	}
	
	override public function init()
	{
%s	}
	
	override public function forwardMessage(msg:String)
	{
		
	}
%s}
''' % (classname, init_code, extra_methods)


def make_actor_hx(classname, init_code, extra_methods=''):
    return HEADER + '''
class %s extends ActorScript
{
	
	public function new(dummy:Int, actor:Actor, dummy2:Engine)
	{
		super(actor);
		nameMap.set("Actor", "actor");
		
	}
	
	override public function init()
	{
%s	}
	
	override public function forwardMessage(msg:String)
	{
		
	}
%s}
''' % (classname, init_code, extra_methods)


def draw_code(label):
    return 'scripts.Design_200_200_BossLib.drawAll(g, "%s");' % label


# ============ Projectiles (Design_201_201) ============
init_proj = 'actor.setActorValue("_pickup", false);\nactor.setActorValue("_born", scripts.Design_200_200_BossLib._clock);'
collide_proj = 'scripts.Design_200_200_BossLib.onProjCollide(actor, event.otherActor, event.thisCollidedWithTile);'
d = make_design([(1, ev_init(init_proj)), (2, ev_collide(collide_proj))])
open(f'{DESIGN_DIR}/Design_201_201_Projectiles.design', 'w', encoding='utf-8').write(d)
h = HEADER + '''
class Design_201_201_Projectiles extends ActorScript
{
	
	public function new(dummy:Int, actor:Actor, dummy2:Engine)
	{
		super(actor);
		nameMap.set("Actor", "actor");
		
	}
	
	override public function init()
	{
''' + indent(init_proj, 2) + '''
	}
	
	override public function forwardMessage(msg:String)
	{
		
	}
	
''' + hx_collide(collide_proj) + '''
}
'''
open(f'{HX_DIR}/Design_201_201_Projectiles.hx', 'w', encoding='utf-8').write(h)

# ============ BreakableWall (Design_202_202) ============
init_wall = 'actor.setActorValue("_wall", true);'
d = make_design([(1, ev_init(init_wall))])
open(f'{DESIGN_DIR}/Design_202_202_BreakableWall.design', 'w', encoding='utf-8').write(d)
h = HEADER + '''
class Design_202_202_BreakableWall extends ActorScript
{
	
	public function new(dummy:Int, actor:Actor, dummy2:Engine)
	{
		super(actor);
		nameMap.set("Actor", "actor");
		
	}
	
	override public function init()
	{
''' + indent(init_wall, 2) + '''
	}
	
	override public function forwardMessage(msg:String)
	{
		
	}
}
'''
open(f'{HX_DIR}/Design_202_202_BreakableWall.hx', 'w', encoding='utf-8').write(h)

# ============ BossEvents (Design_90_90) ============
init_boss = 'scripts.Design_200_200_BossLib.onBossInit(actor);'
stomped = 'scripts.Design_200_200_BossLib.damageBoss(actor);'
step_boss = 'scripts.Design_200_200_BossLib.onBossTick(actor, elapsedTime);'
d = make_design([(1, ev_init(init_boss)), (2, ev_custom('stomped', stomped)), (3, ev_step(step_boss))])
open(f'{DESIGN_DIR}/Design_90_90_BossEvents.design', 'w', encoding='utf-8').write(d)
h = HEADER + '''
class Design_90_90_BossEvents extends ActorScript
{
	
	public function new(dummy:Int, actor:Actor, dummy2:Engine)
	{
		super(actor);
		nameMap.set("Actor", "actor");
		
	}
	
	override public function init()
	{
''' + indent(init_boss, 2) + '''
	}
	
	override public function forwardMessage(msg:String)
	{
		
	}
	
''' + hx_custom('stomped', stomped) + hx_step(step_boss) + '''
}
'''
open(f'{HX_DIR}/Design_90_90_BossEvents.hx', 'w', encoding='utf-8').write(h)

# ============ SceneEvents_8 .. 12 (Levels 9-13) ============
# 8 (Level 9): region -> 9; 9 (Level 10): region -> 13 (BOSS3!); 10 (Level 11): -> 11 + walls
# 11 (Level 12): -> 12 + walls; 12 (Level 13): -> 16 (FINAL) + walls
scene_defs = {
    8:  dict(label='Level 9 / 18',  region=(0, 9),  init=None),
    9:  dict(label='Level 10 / 18', region=(0, 13), init=None),
    10: dict(label='Level 11 / 18', region=(0, 11), init='scripts.Design_200_200_BossLib.spawnWalls();'),
    11: dict(label='Level 12 / 18', region=(0, 12), init='scripts.Design_200_200_BossLib.spawnWalls();'),
    12: dict(label='Level 13 / 18', region=(0, 16), init='scripts.Design_200_200_BossLib.spawnWalls();'),
}
# цели регионов задаются через scene-change-color? Нет — единообразно через custom-code goScene:
for n, cfg in scene_defs.items():
    reg_id, target = cfg['region']
    region_body = 'if (scripts.Design_200_200_BossLib.canExit()) scripts.Design_200_200_BossLib.goScene(%d);' % target
    events = [(1, ev_region(reg_id, 42, region_body)), (4, ev_draw(draw_code(cfg['label'])))]
    init_id = None
    if cfg['init']:
        events.append((8, ev_init(cfg['init'])))
        init_id = 8
    d = make_design(events)
    open(f'{DESIGN_DIR}/SceneEvents_{n}.design', 'w', encoding='utf-8').write(d)
    init_body = hx_region(reg_id, 42, region_body) + hx_draw(draw_code(cfg['label']))
    if cfg['init']:
        init_body += indent(cfg['init'], 2) + '\n\t\t\n'
    h = make_scene_hx(f'SceneEvents_{n}', init_body)
    open(f'{HX_DIR}/SceneEvents_{n}.hx', 'w', encoding='utf-8').write(h)

# ============ SceneEvents_13 (BOSS3): region gated -> 10 (Level 11); init beginFight(3,6) ============
region_body = 'if (scripts.Design_200_200_BossLib.canExit()) scripts.Design_200_200_BossLib.goScene(10);'
init13 = 'scripts.Design_200_200_BossLib.beginFight(3, 6);'
d = make_design([(1, ev_region(0, 42, region_body)), (4, ev_draw(draw_code('BOSS 3'))), (8, ev_init(init13))])
open(f'{DESIGN_DIR}/SceneEvents_13.design', 'w', encoding='utf-8').write(d)
h = make_scene_hx('SceneEvents_13',
                  hx_region(0, 42, region_body) + hx_draw(draw_code('BOSS 3')) + indent(init13, 2) + '\n\t\t\n')
open(f'{HX_DIR}/SceneEvents_13.hx', 'w', encoding='utf-8').write(h)

# ============ SceneEvents_14 (BOSS2): init beginFight(2,0)+dialog3; без региона ============
init14 = 'scripts.Design_200_200_BossLib.beginFight(2, 0);\nscripts.Design_200_200_BossLib.startDialog(3);'
d = make_design([(4, ev_draw(draw_code('BOSS 2'))), (8, ev_init(init14))])
open(f'{DESIGN_DIR}/SceneEvents_14.design', 'w', encoding='utf-8').write(d)
h = make_scene_hx('SceneEvents_14', hx_draw(draw_code('BOSS 2')) + indent(init14, 2) + '\n\t\t\n')
open(f'{HX_DIR}/SceneEvents_14.hx', 'w', encoding='utf-8').write(h)

# ============ SceneEvents_15 (BOSS1): init beginFight(1,5)+dialog1 ============
init15 = 'scripts.Design_200_200_BossLib.beginFight(1, 5);\nscripts.Design_200_200_BossLib.startDialog(1);'
d = make_design([(4, ev_draw(draw_code('BOSS 1'))), (8, ev_init(init15))])
open(f'{DESIGN_DIR}/SceneEvents_15.design', 'w', encoding='utf-8').write(d)
h = make_scene_hx('SceneEvents_15', hx_draw(draw_code('BOSS 1')) + indent(init15, 2) + '\n\t\t\n')
open(f'{HX_DIR}/SceneEvents_15.hx', 'w', encoding='utf-8').write(h)

# ============ SceneEvents_16 (BOSS3 FINAL): init beginFight(4,8)+dialog5 ============
init16 = 'scripts.Design_200_200_BossLib.beginFight(4, 8);\nscripts.Design_200_200_BossLib.startDialog(5);'
d = make_design([(4, ev_draw(draw_code('FINAL BOSS'))), (8, ev_init(init16))])
open(f'{DESIGN_DIR}/SceneEvents_16.design', 'w', encoding='utf-8').write(d)
h = make_scene_hx('SceneEvents_16', hx_draw(draw_code('FINAL BOSS')) + indent(init16, 2) + '\n\t\t\n')
open(f'{HX_DIR}/SceneEvents_16.hx', 'w', encoding='utf-8').write(h)

print('Сгенерированы: Projectiles, BreakableWall, BossEvents, SceneEvents_8..16')
