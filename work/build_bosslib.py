#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Генератор BossLib: snippets/Design_200_200_BossLib.design + .cache/behavior-hx/Design_200_200_BossLib.hx"""
import html, os

CHUNKS = []

CHUNKS.append(r'''
// ==================== BossLib: библиотека боссов, диалогов и HUD ====================
public static var _pinX:Float = 0;
public static var _pinY:Float = 0;
public static var _clock:Float = 0;

public static function ga(n:String):Float
{
    return asNumber(getGameAttribute(n));
}

public static function sa(n:String, v:Dynamic):Void
{
    setGameAttribute(n, v);
}

public static function sceneId():Int
{
    return Engine.engine.scene.ID;
}

public static function findActorOfType(tid:Int):Actor
{
    Engine.engine.allActors.reuseIterator = false;
    for (a in Engine.engine.allActors)
    {
        if (a != null && !a.dead && !a.recycled && a.getType() != null && a.getType().ID == tid)
        {
            Engine.engine.allActors.reuseIterator = true;
            return a;
        }
    }
    Engine.engine.allActors.reuseIterator = true;
    return null;
}

public static function goScene(n:Int):Void
{
    sa("frozen", 1);
    switchScene(GameModel.get().scenes.get(n).getID(), createFadeOut(1, Utils.getColorRGB(0, 0, 0)), createFadeIn(1, Utils.getColorRGB(0, 0, 0)));
}

public static function startDialog(id:Int):Void
{
    var m:Actor = findActorOfType(42);
    if (m != null)
    {
        _pinX = m.getX();
        _pinY = m.getY();
    }
    sa("dialogOn", 1);
    sa("dialogId", id);
    sa("dialogIdx", 0);
    sa("dialogT", 0);
    sa("frozen", 1);
}
''')

CHUNKS.append(r'''
public static function dCount(id:Int):Int
{
    return switch (id)
    {
        case 1: 3;
        case 4: 2;
        case 5: 3;
        case 6: 2;
        default: 1;
    };
}

public static function dSpeaker(id:Int, i:Int):String
{
    return switch (id)
    {
        case 1: (i == 1 ? "МАРИО" : "БОСС");
        default: "БОСС";
    };
}

public static function dLine(id:Int, i:Int):String
{
    return switch (id)
    {
        case 1:
            switch (i)
            {
                case 0: "Так, так, так... Кто же это? Ты хочешь меня остановить?";
                case 1: "Да!";
                default: "Ну так вот - ты не угадал!";
            }
        case 2: "Ты меня, по видимому, переиграл... Ладно, я думаю, ты такого не ожидал!";
        case 3: "Снова ты?! Что ж, попробуй отбить мои прыжки! Жми X как сумасшедший!";
        case 4:
            switch (i)
            {
                case 0: "Ты думаешь, это победа? Это ещё не всё!";
                default: "Я спрятал бомбу прямо под землёй... У тебя меньше минуты. БЕГИ!";
            }
        case 5:
            switch (i)
            {
                case 0: "Ты так и не отстанешь?";
                case 1: "Ладно, хватит, мне я думаю, поддаваться.";
                default: "Я хочу сообщить: если ты продолжишь сопротивление, то придётся использовать полностью всю свою артиллерию - и тебе это явно не понравится!";
            }
        case 6:
            switch (i)
            {
                case 0: "Всё... Ты победил. Я сдаюсь.";
                default: "Ты оказался сильнее, чем я думал...";
            }
        default: "";
    };
}

public static function endDialog():Void
{
    var id:Int = Std.int(ga("dialogId"));
    sa("dialogOn", 0);
    sa("dialogId", 0);
    sa("dialogT", 0);
    if (id == 1 || id == 3 || id == 5)
    {
        sa("frozen", 0);
        sa("bossState", 1);
        sa("jumpT", 0);
    }
    else if (id == 2)
    {
        sa("whiteFlash", 3.4);
        playSound(getSound(116));
        runLater(1000 * 2.4, function(t:TimedTask):Void { goScene(4); }, null);
    }
    else if (id == 4)
    {
        sa("escapeTimer", 60);
        sa("timerOn", 1);
        sa("bossState", 4);
        goScene(6);
    }
    else if (id == 6)
    {
        sa("whiteFlash", 2.8);
        runLater(1000 * 2.4, function(t:TimedTask):Void { goScene(19); }, null);
    }
}
''')

CHUNKS.append(r'''
public static function beginFight(f:Int, hp:Int):Void
{
    sa("bossFight", f);
    sa("bossHP", hp);
    sa("bossMaxHP", hp);
    sa("bossState", 0);
    sa("bossDir", -1);
    sa("xPhase", 0);
    sa("xSpam", 0);
    sa("attackT", 0);
    sa("jumpT", 0);
    sa("lungeT", 0);
    sa("dinoT", 0);
    sa("lungeOn", 0);
    sa("stunT", 0);
    sa("shootCD", 0);
    if (f == 3) sa("bossState", 1);
}

public static function canExit():Bool
{
    return (ga("bossFight") < 0.5 || ga("bossHP") <= 0);
}

public static var _lastHit:Float = -9;

public static function damageBoss(a:Actor):Void
{
    if (ga("bossState") < 0.5 || ga("bossState") > 1.5) return;
    if (_clock - _lastHit < 0.4) return;
    _lastHit = _clock;
    var f:Int = Std.int(ga("bossFight"));
    if (f == 2) return;
    sa("bossHP", ga("bossHP") - 1);
    sa("whiteFlash", 0.12);
    playSound(getSound(115));
    a.setYVelocity(-10);
    if (ga("bossHP") <= 0)
    {
        if (f == 1)
        {
            sa("bossState", 2);
            sa("stunT", 99);
            playSound(getSound(115));
            playSound(getSound(116));
            sa("whiteFlash", 0.6);
            var m2:Actor = findActorOfType(42);
            var away2:Float = (a.getX() > (m2 != null ? m2.getX() : 400)) ? 1 : -1;
            a.setXY(a.getX() + away2 * 110, a.getY() - 24, true, true);
            startDialog(2);
        }
        else if (f == 3)
        {
            sa("bossState", 4);
            a.setYVelocity(-30);
            a.setXVelocity(0);
            playSound(getSound(115));
            playSound(getSound(116));
            sa("whiteFlash", 0.6);
            var fi:Actor = createRecycledActor(getActorType(300), a.getX(), a.getY() - 16, 0);
            fi.setActorValue("_pickup", true);
            fi.setActorValue("_own", 0);
            fi.setActorValue("_born", _clock);
            fi.setYVelocity(2);
        }
        else if (f == 4)
        {
            sa("bossState", 5);
            sa("stunT", 99);
            playSound(getSound(115));
            playSound(getSound(116));
            sa("whiteFlash", 0.6);
            var m3:Actor = findActorOfType(42);
            var away3:Float = (a.getX() > (m3 != null ? m3.getX() : 400)) ? 1 : -1;
            a.setXY(a.getX() + away3 * 110, a.getY() - 24, true, true);
            a.setXVelocity(0);
            startDialog(6);
        }
    }
}

public static function onXWin():Void
{
    var f:Int = Std.int(ga("bossFight"));
    var b:Actor = findActorOfType(205);
    sa("bossState", 2);
    if (b != null)
    {
        var m:Actor = findActorOfType(42);
        var away:Float = (b.getX() > (m != null ? m.getX() : 400)) ? 1 : -1;
        b.setYVelocity(-26);
        b.setXVelocity(away * 26);
        playSound(getSound(116));
    }
    if (f == 2) sa("stunT", 1.8);
    else sa("stunT", 2.5);
}
''')

CHUNKS.append(r'''
public static function onBossInit(a:Actor):Void
{
    if (ga("bossDir") > 0) a.setAnimation("Walk (R)"); else a.setAnimation("Walk (L)");
}

public static function throwIce(b:Actor, px:Float):Void
{
    var sgn:Float = (px > b.getX() ? 1 : -1);
    var i:Actor = createRecycledActor(getActorType(301), b.getX() + sgn * 46, b.getY() - 12, 0);
    i.setXVelocity(sgn * 11);
    i.setYVelocity(0);
    i.setActorValue("_pickup", false);
    i.setActorValue("_own", 205);
    i.setActorValue("_born", _clock);
    playSound(getSound(113));
}

public static function throwFire(b:Actor, px:Float):Void
{
    var sgn:Float = (px > b.getX() ? 1 : -1);
    var i:Actor = createRecycledActor(getActorType(300), b.getX() + sgn * 46, b.getY() - 12, 0);
    i.setXVelocity(sgn * 13);
    i.setYVelocity(0);
    i.setActorValue("_pickup", false);
    i.setActorValue("_own", 205);
    i.setActorValue("_born", _clock);
    playSound(getSound(115));
}

public static function onBossTick(b:Actor, elapsed:Float):Void
{
    var dt:Float = elapsed / 1000.0;
    var st:Int = Std.int(ga("bossState"));
    if (ga("dialogOn") > 0.5) { b.setXVelocity(0); return; }
    if (b.getX() < 56) b.setXY(56, b.getY(), true, true);
    if (b.getX() > 744) b.setXY(744, b.getY(), true, true);
    if (b.getY() < 30) b.setXY(b.getX(), 30, true, true);
    if (st == 0) { b.setXVelocity(0); return; }
    if (st == 2)
    {
        b.setXVelocity(b.getXVelocity() * 0.90);
        sa("stunT", ga("stunT") - dt);
        if (ga("stunT") <= 0)
        {
            if (Std.int(ga("bossFight")) == 2) { sa("bossState", 3); startDialog(4); }
            else sa("bossState", 1);
        }
        return;
    }
    if (st == 4)
    {
        b.setXVelocity(0);
        if (b.getY() > 540) recycleActor(b);
        return;
    }
    if (st == 5) { b.setXVelocity(0); return; }
    if (st != 1) return;

    var f:Int = Std.int(ga("bossFight"));
    var m:Actor = findActorOfType(42);
    var px:Float = (m != null ? m.getX() : 400);

    if (ga("xPhase") > 0.5)
    {
        b.setXVelocity((px > b.getX() ? 3 : -3));
        sa("jumpT", ga("jumpT") - dt);
        if (ga("jumpT") <= 0) { sa("jumpT", 1.1); b.setYVelocity(-11); }
        return;
    }
    if (f == 2)
    {
        b.setXVelocity((px > b.getX() ? 3.2 : -3.2));
        if (px > b.getX()) b.setAnimation("Walk (R)"); else b.setAnimation("Walk (L)");
        sa("jumpT", ga("jumpT") - dt);
        if (ga("jumpT") <= 0)
        {
            sa("jumpT", 1.1);
            b.setYVelocity(-30);
            b.setXVelocity((px > b.getX() ? 11 : -11));
            sa("lungeOn", 1);
        }
        if (ga("lungeOn") > 0 && Math.abs(b.getYVelocity()) > 8 && Math.abs(b.getX() - px) < 70 && Math.abs(b.getY() - (m != null ? m.getY() : 300)) < 90)
        {
            sa("lungeOn", 0);
            sa("xPhase", 1);
            sa("xSpam", 0);
            sa("frozen", 1);
            sa("whiteFlash", 0.35);
        }
        return;
    }

    var dir:Float = ga("bossDir");
    b.setXVelocity(dir * 5);
    if (b.getX() < 70) sa("bossDir", 1);
    if (b.getX() > 730) sa("bossDir", -1);
    if (dir > 0) b.setAnimation("Walk (R)"); else b.setAnimation("Walk (L)");

    sa("attackT", ga("attackT") + dt);
    if (f == 1)
    {
        if (ga("attackT") > 2.0) { sa("attackT", 0); throwIce(b, px); }
        return;
    }

    if (ga("attackT") > 2.6)
    {
        sa("attackT", 0);
        if (Math.random() < 0.5) throwIce(b, px); else throwFire(b, px);
    }
    sa("jumpT", ga("jumpT") - dt);
    if (ga("jumpT") <= 0)
    {
        sa("jumpT", 5);
        b.setYVelocity(-28);
        b.setXVelocity((px > b.getX() ? 8 : -8));
        sa("lungeOn", 1);
    }
    sa("lungeT", ga("lungeT") + dt);
    if (ga("lungeOn") > 0)
    {
        sa("lungeOn", ga("lungeOn") - dt);
        b.setXVelocity((px > b.getX() ? 1 : -1) * 14);
    }
    else if (ga("lungeT") > 12)
    {
        sa("lungeT", 0);
        sa("lungeOn", 1.2);
    }
    if (ga("lungeOn") > 0 && Math.abs(b.getYVelocity()) > 8 && Math.abs(b.getX() - px) < 70 && Math.abs(b.getY() - (m != null ? m.getY() : 300)) < 90 && ga("xSpam") <= 0)
    {
        sa("lungeOn", 0);
        sa("xPhase", 1);
        sa("xSpam", 0);
        sa("frozen", 1);
        sa("whiteFlash", 0.35);
    }
    if (f == 4)
    {
        sa("dinoT", ga("dinoT") + dt);
        if (ga("dinoT") > 4.5)
        {
            sa("dinoT", 0);
            createRecycledActor(getActorType(61), 120 + Math.random() * 560, 60, 0);
            playSound(getSound(113));
        }
    }
}
''')

CHUNKS.append(r'''
public static function gameOver():Void
{
    sa("lives", 3);
    sa("coins", 0);
    sa("frozen", 0);
    sa("dialogOn", 0);
    sa("dialogId", 0);
    sa("bossFight", 0);
    sa("bossHP", 0);
    sa("bossMaxHP", 0);
    sa("bossState", 0);
    sa("timerOn", 0);
    sa("escapeTimer", 0);
    sa("hasFireball", 0);
    sa("whiteFlash", 0);
    sa("xPhase", 0);
    sa("xSpam", 0);
    sa("shootCD", 0);
    goScene(0);
}

public static function hurtPlayer(p:Actor):Void
{
    if (ga("frozen") > 0.5) return;
    sa("lives", ga("lives") - 1);
    playSound(getSound(116));
    if (ga("lives") < 1) gameOver();
    else reloadCurrentScene(createFadeOut(1, Utils.getColorRGB(0, 0, 0)), createFadeIn(1, Utils.getColorRGB(0, 0, 0)));
}

public static function onProjCollide(self:Actor, other:Actor, withTile:Bool):Void
{
    if (self == null || self.dead || self.recycled) return;
    if (asBoolean(self.getActorValue("_pickup"))) return;
    var tid:Int = self.getType().ID;
    var own:Int = Std.int(asNumber(self.getActorValue("_own")));
    if (withTile || other == null)
    {
        recycleActor(self);
        return;
    }
    if (other.dead || other.recycled) return;
    var oid:Int = other.getType().ID;
    if (oid == 300 || oid == 301) return;
    if (own == oid) return;
    if (oid == 302)
    {
        if (tid == 300 && own == 42)
        {
            recycleActor(other);
            playSound(getSound(116));
        }
        recycleActor(self);
        return;
    }
    if (oid == 42)
    {
        if (tid == 301 && own == 205 && (_clock - asNumber(self.getActorValue("_born"))) > 0.15)
        {
            hurtPlayer(other);
            recycleActor(self);
        }
        return;
    }
    if (oid == 205)
    {
        if (tid == 300 && own == 42 && (_clock - asNumber(self.getActorValue("_born"))) > 0.15) damageBoss(other);
        recycleActor(self);
        return;
    }
    if (tid == 300 && own == 42 && (_clock - asNumber(self.getActorValue("_born"))) > 0.15)
    {
        if (oid == 61 || oid == 63 || oid == 48 || oid == 50 || oid == 53 || oid == 56)
        {
            recycleActor(other);
            playSound(getSound(115));
        }
    }
    recycleActor(self);
}

public static function tick(elapsed:Float):Void
{
    _clock += elapsed / 1000.0;
    if (ga("dialogOn") > 0.5)
    {
        var idx:Int = Std.int(ga("dialogIdx"));
        sa("dialogT", ga("dialogT") + elapsed / 1000.0);
        if (ga("dialogT") > 3.2 || isKeyPressed("action1") || isKeyPressed("action2") || isKeyPressed("enter"))
        {
            if (idx + 1 >= dCount(Std.int(ga("dialogId")))) endDialog();
            else { sa("dialogIdx", idx + 1); sa("dialogT", 0); }
        }
    }
    if (ga("whiteFlash") > 0) sa("whiteFlash", ga("whiteFlash") - (elapsed / 1000.0) * 0.45);
    if (ga("shootCD") > 0) sa("shootCD", ga("shootCD") - elapsed / 1000.0);
    if (ga("xPhase") > 0.5)
    {
        if (isKeyPressed("action2")) sa("xSpam", ga("xSpam") + 18);
        sa("xSpam", ga("xSpam") - (elapsed / 1000.0) * 8);
        if (ga("xSpam") >= 100) { sa("xPhase", 0); sa("xSpam", 0); sa("frozen", 0); onXWin(); }
    }
    if (ga("timerOn") > 0.5 && ga("dialogOn") < 0.5)
    {
        sa("escapeTimer", ga("escapeTimer") - elapsed / 1000.0);
        if (ga("escapeTimer") <= 0)
        {
            sa("lives", ga("lives") - 1);
            if (ga("lives") < 1) { sa("timerOn", 0); gameOver(); }
            else { sa("escapeTimer", 60); reloadCurrentScene(createFadeOut(1, Utils.getColorRGB(0, 0, 0)), createFadeIn(1, Utils.getColorRGB(0, 0, 0))); }
        }
    }
}

public static function playerTick(a:Actor, elapsed:Float):Void
{
    if (ga("frozen") > 0.5 && (ga("dialogOn") > 0.5 || ga("xPhase") > 0.5))
    {
        if (ga("xPhase") < 0.5) a.setXY(_pinX, _pinY, true, true);
        a.setXVelocity(0);
        a.setYVelocity(0);
    }
    if ((sceneId() == 4 || sceneId() == 5) && ga("frozen") < 0.5)
    {
        if (!isKeyDown("left") && !isKeyDown("right")) a.setXVelocity(a.getXVelocity() * 1.018);
    }
    if (ga("hasFireball") < 0.5 && isKeyDown("interact"))
    {
        Engine.engine.allActors.reuseIterator = false;
        for (o in Engine.engine.allActors)
        {
            if (o != null && !o.dead && !o.recycled && o.getType() != null && o.getType().ID == 300 && asBoolean(o.getActorValue("_pickup")))
            {
                if (Math.abs(o.getX() - a.getX()) < 100 && Math.abs(o.getY() - a.getY()) < 110)
                {
                    sa("hasFireball", 1);
                    playSound(getSound(115));
                    recycleActor(o);
                    break;
                }
            }
        }
        Engine.engine.allActors.reuseIterator = true;
    }
    if (ga("hasFireball") > 0.5 && ga("shootCD") <= 0 && isKeyDown("shoot") && ga("frozen") < 0.5 && ga("xPhase") < 0.5)
    {
        sa("shootCD", 2);
        var dirX:Float = 1;
        if (a.currAnimationName != null && a.currAnimationName.indexOf("Left") >= 0) dirX = -1;
        var fi:Actor = createRecycledActor(getActorType(300), a.getX() + dirX * 30, a.getY() - 8, 0);
        fi.setXVelocity(dirX * 16);
        fi.setYVelocity(-1);
        fi.setActorValue("_pickup", false);
        fi.setActorValue("_own", 42);
        fi.setActorValue("_born", _clock);
        playSound(getSound(113));
    }
}

public static function spawnWalls():Void
{
    var s:Int = sceneId();
    var spots:Array<Array<Float>> = [];
    if (s == 10) spots = [[700, 240], [764, 240], [700, 304], [1500, 220], [1564, 220]];
    else if (s == 11) spots = [[900, 240], [964, 240], [900, 304], [1900, 230], [1964, 230]];
    else spots = [[800, 240], [864, 240], [800, 304], [1700, 230], [1764, 230]];
    for (p in spots) createRecycledActor(getActorType(302), p[0], p[1], 0);
}
''')

CHUNKS.append(r'''
public static var _tcache:Map<String, BitmapData> = new Map<String, BitmapData>();

public static function makeFmt(c:Int):openfl.text.TextFormat
{
    var f:openfl.text.TextFormat = new openfl.text.TextFormat("_sans", 20, c);
    f.bold = true;
    return f;
}

public static function textBmp(s:String):BitmapData
{
    var bmp:BitmapData = _tcache.get(s);
    if (bmp != null) return bmp;
    var probe:openfl.text.TextField = new openfl.text.TextField();
    probe.autoSize = openfl.text.TextFieldAutoSize.LEFT;
    probe.selectable = false;
    probe.mouseEnabled = false;
    probe.defaultTextFormat = makeFmt(0xFFFFFF);
    probe.text = s;
    var w:Int = Std.int(probe.width) + 14;
    var h:Int = Std.int(probe.height) + 14;
    bmp = new BitmapData(w, h, true, 0x00000000);
    for (oi in 0...3)
    {
        for (oj in 0...3)
        {
            var ox:Int = (oi - 1) * 2;
            var oy:Int = (oj - 1) * 2;
            var tf:openfl.text.TextField = new openfl.text.TextField();
            tf.autoSize = openfl.text.TextFieldAutoSize.LEFT;
            tf.selectable = false;
            tf.mouseEnabled = false;
            tf.defaultTextFormat = makeFmt(0x000000);
            tf.text = s;
            var mtx:openfl.geom.Matrix = new openfl.geom.Matrix();
            mtx.translate(7 + ox, 7 + oy);
            bmp.draw(tf, mtx);
        }
    }
    var tw:openfl.text.TextField = new openfl.text.TextField();
    tw.autoSize = openfl.text.TextFieldAutoSize.LEFT;
    tw.selectable = false;
    tw.mouseEnabled = false;
    tw.defaultTextFormat = makeFmt(0xFFFFFF);
    tw.text = s;
    var mtx2:openfl.geom.Matrix = new openfl.geom.Matrix();
    mtx2.translate(7, 7);
    bmp.draw(tw, mtx2);
    _tcache.set(s, bmp);
    return bmp;
}

public static function drawText(g:G, s:String, x:Float, y:Float):Void
{
    g.drawImage(textBmp(s), x, y);
}

public static function drawWrapped(g:G, s:String, x:Float, y:Float, maxW:Float):Void
{
    var words:Array<String> = s.split(" ");
    var line:String = "";
    var yy:Float = y;
    for (wd in words)
    {
        var test:String = (line.length == 0 ? wd : line + " " + wd);
        if (textBmp(test).width > maxW && line.length > 0)
        {
            drawText(g, line, x, yy);
            yy += 28;
            line = wd;
        }
        else line = test;
    }
    if (line.length > 0) drawText(g, line, x, yy);
}
''')

CHUNKS.append(r'''
public static function drawAll(g:G, label:String):Void
{
    drawText(g, "Lives: " + Std.string(Std.int(ga("lives"))), 10, 6);
    drawText(g, "Coins: " + Std.string(Std.int(ga("coins"))), 10, 28);
    drawText(g, label, 470, 6);
    if (ga("bossMaxHP") > 0 && ga("bossHP") > 0 && ga("bossFight") > 0 && ga("bossState") < 4.5)
    {
        var w:Float = 260 * (ga("bossHP") / ga("bossMaxHP"));
        g.fillColor = Utils.convertColor(Utils.getColorRGB(25, 25, 25));
        g.fillRect(188, 8, 264, 24);
        g.fillColor = Utils.convertColor(Utils.getColorRGB(220, 40, 40));
        g.fillRect(190, 10, w, 20);
        drawText(g, "BOSS", 292, 10);
    }
    if (ga("xPhase") > 0.5)
    {
        drawText(g, "ЖМИ X!!!", 272, 88);
        var w2:Float = 300 * Math.min(1, Math.max(0, ga("xSpam") / 100));
        g.fillColor = Utils.convertColor(Utils.getColorRGB(25, 25, 25));
        g.fillRect(168, 114, 304, 26);
        g.fillColor = Utils.convertColor(Utils.getColorRGB(255, 200, 0));
        g.fillRect(170, 116, w2, 22);
    }
    if (ga("timerOn") > 0.5)
    {
        var t:Int = Std.int(Math.max(0, ga("escapeTimer")));
        drawText(g, "БОМБА! Беги: " + Std.string(t) + " с", 218, 58);
    }
    if (ga("dialogOn") > 0.5)
    {
        var id:Int = Std.int(ga("dialogId"));
        var i:Int = Std.int(ga("dialogIdx"));
        g.fillColor = Utils.convertColor(Utils.getColorRGB(12, 12, 32));
        g.fillRect(36, 328, 568, 132);
        g.fillColor = Utils.convertColor(Utils.getColorRGB(255, 255, 255));
        g.drawRect(36, 328, 568, 132);
        drawText(g, dSpeaker(id, i), 52, 338);
        drawWrapped(g, dLine(id, i), 52, 364, 540);
        drawText(g, "[Z/X/Enter] - далее", 448, 436);
    }
    if (ga("whiteFlash") > 0)
    {
        g.alpha = Math.min(1, ga("whiteFlash"));
        g.fillColor = Utils.convertColor(Utils.getColorRGB(255, 255, 255));
        g.fillRect(-20, -20, 720, 560);
        g.alpha = 1;
    }
}
''')

HEADER = open('/tmp/hx_header.txt', encoding='utf-8').read()

body_hx = '\n'.join(CHUNKS)

hx = HEADER + '''
class Design_200_200_BossLib extends ActorScript
{
\t
\tpublic function new(dummy:Int, actor:Actor, dummy2:Engine)
\t{
\t\tsuper(actor);
\t\tnameMap.set("Actor", "actor");
\t\t
\t}
\t
\toverride public function init()
\t{
\t\t
\t}
\t
\toverride public function forwardMessage(msg:String)
\t{
\t\t
\t}
''' + body_hx + '''
}
'''

os.makedirs('.cache/behavior-hx', exist_ok=True)
open('.cache/behavior-hx/Design_200_200_BossLib.hx', 'w', encoding='utf-8').write(hx)

# --- design XML ---
groups_code = []
for i, chunk in enumerate(CHUNKS):
    groups_code.append(
        '                <code-long comment="false" x="26" y="%d">\n'
        '                    <int id="0" val="%s"/>\n'
        '                </code-long>\n' % (40 + i * 30, html.escape(chunk.strip(), quote=True))
    )
design = '''<?xml version="1.0" encoding="UTF-8" standalone="no"?>
<groups>
    <group eventID="1" id="0">
        <event-custom-code comment="false" x="15" y="15">
            <group eventID="1" id="-1">
%s            </group>
        </event-custom-code>
    </group>
    <group eventID="1" id="-1"/>
</groups>
''' % ''.join(groups_code)
open('snippets/Design_200_200_BossLib.design', 'w', encoding='utf-8').write(design)
print('BossLib: design + hx записаны, чанков:', len(CHUNKS))
