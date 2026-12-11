using Godot;

namespace Witness;

/// <summary>
/// v4.05 专用验收截图：在同一江桥关卡内强制指定「地区幕 + 天气档位」，
/// 逐张截出 三幕背景 与 四级天气，供用户核对分幕换景/天气渐变效果。
/// 由 scenes/CaptureWeatherAct.tscn 独立运行（窗口模式，截完自动退出）。
/// </summary>
public partial class CaptureWeatherAct : Node
{
    private SubViewport _sub;
    private JiangqiaoLevel _lvl;
    private bool _started;
    private bool _introDismissed;
    private bool _busy;
    private float _t;
    private int _step;

    // (幕, 天气权重, 文件名, 玩家X, 时刻hour; hour<0 表示固定白天11点)
    private static readonly (int act, float wx, string file, float px, float hour)[] Shots =
    {
        (0, 0.00f, "wx_act1_clear.png",      620f,  11f),   // 第一幕 江桥 晴天
        (0, 0.33f, "wx_act1_lightsnow.png",  620f,  11f),   // 第一幕 小雪
        (1, 0.66f, "wx_act2_moderate.png",   2400f, 11f),   // 第二幕 三间房 中风雪
        (2, 1.00f, "wx_act3_blizzard.png",   4100f, 11f),   // 第三幕 蘑菇溪 暴风雪
        (0, 0.20f, "wx_dawn_0632.png",       900f,  6.53f), // 日出 06:32
        (0, 0.20f, "wx_dusk_1629.png",       900f,  16.48f),// 日落 16:29
        (0, 0.20f, "wx_night_1900.png",      900f,  19.0f), // 入夜
    };

    public override void _Ready()
    {
        _sub = new SubViewport();
        _sub.Size = new Vector2I(1280, 720);
        _sub.RenderTargetUpdateMode = SubViewport.UpdateMode.Always;
        AddChild(_sub);
        _lvl = new JiangqiaoLevel(new Main());
        _lvl.DebugClock = 11.0f;              // 固定冬日白天，排除昼夜干扰
        _sub.AddChild(_lvl);
        _started = true;
        _t = 0f;
        _step = 0;
        _busy = false;
        _introDismissed = false;
        ApplyShot(0);
        GD.Print("CAPTURE_WEATHERACT _Ready done");
    }

    private void ApplyShot(int i)
    {
        var s = Shots[i];
        _lvl.DebugAct = s.act;
        _lvl.DebugWeather = s.wx;
        _lvl.DebugClock = s.hour;             // 逐帧指定时刻，验证昼夜连续渐变
        if (_lvl._player != null)
            _lvl._player.Position = new Vector2(s.px, JiangqiaoLevel.GroundY - 2f);
    }

    public override void _Process(double delta)
    {
        if (!_started || _busy || _step >= Shots.Length) return;
        _t += (float)delta;
        // intro 需 armed(>0.35s) 才能被 advance 关掉；0.6s 按、0.85s 松。
        if (!_introDismissed && _t > 0.6f)
        {
            Input.ActionPress("advance");
            _introDismissed = true;
            GetTree().CreateTimer(0.25f).Timeout += () => Input.ActionRelease("advance");
        }
        // 第一张从 1.6s 开始（intro 淡出完成），之后按 busy 解锁节奏推进
        if (_t < 1.6f + 1.0f * _step) return;
        _busy = true;
        int idx = _step;
        _ = SaveShotAsync(Shots[idx].file, () =>
        {
            GD.Print("CAPTURE_WEATHERACT saved " + Shots[idx].file);
            _step++;
            if (_step < Shots.Length) ApplyShot(_step);
            else GetTree().CreateTimer(0.5f).Timeout += () => GetTree().Quit();
            _busy = false;
        });
    }

    private async System.Threading.Tasks.Task SaveShotAsync(string name, System.Action onDone)
    {
        Image img = null;
        for (int attempt = 0; attempt < 40 && img == null; attempt++)
        {
            await ToSignal(GetTree(), SceneTree.SignalName.ProcessFrame);
            img = _sub.GetTexture()?.GetImage();
        }
        if (img == null) GD.PushError("no viewport texture for " + name);
        else img.SavePng("res://_shots/" + name);
        onDone?.Invoke();
    }
}
