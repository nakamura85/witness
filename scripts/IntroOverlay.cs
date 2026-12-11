using System;
using Godot;

namespace Witness;

/// <summary>
/// 幕间黑屏：日期 + 幕间导语（+ 真实历史人物注释行）。
/// 空格/回车推进。每位具名真实人物首次出场时，注释行显示
/// 「真实历史人物 · 详见史料卡 X」（GDD §4.3 呈现伦理铁律）。
/// </summary>
public partial class IntroOverlay : CanvasLayer
{
    private Label _date, _text, _note, _hint;
    private Action _onDone;
    private float _t;
    private bool _armed;
    private ColorRect _bg;
    private float _fadeA = 0.94f;
    private bool _dismissing;

    public IntroOverlay() { Layer = 30; }

    public override void _Ready()
    {
        _bg = new ColorRect { Color = new Color(0.055f, 0.05f, 0.045f, 0.94f) };
        _bg.SetAnchorsPreset(Control.LayoutPreset.FullRect);
        AddChild(_bg);

        var center = new CenterContainer();
        center.SetAnchorsPreset(Control.LayoutPreset.FullRect);
        AddChild(center);

        var box = new VBoxContainer();
        box.AddThemeConstantOverride("separation", 18);
        center.AddChild(box);

        _date = new Label();
        _date.AddThemeFontSizeOverride("font_size", 18);
        _date.AddThemeColorOverride("font_color", new Color(0.72f, 0.68f, 0.58f));
        _date.HorizontalAlignment = HorizontalAlignment.Center;
        box.AddChild(_date);

        _text = new Label();
        _text.AddThemeFontSizeOverride("font_size", 23);
        _text.AddThemeColorOverride("font_color", new Color(0.91f, 0.86f, 0.75f));
        _text.AutowrapMode = TextServer.AutowrapMode.WordSmart;
        _text.CustomMinimumSize = new Vector2(780, 0);
        _text.HorizontalAlignment = HorizontalAlignment.Center;
        box.AddChild(_text);

        _note = new Label();
        _note.AddThemeFontSizeOverride("font_size", 14);
        _note.AddThemeColorOverride("font_color", new Color(0.72f, 0.34f, 0.28f));
        _note.HorizontalAlignment = HorizontalAlignment.Center;
        _note.Visible = false;
        box.AddChild(_note);

        _hint = new Label { Text = Loc.I.T("ui_advance_hint") };
        _hint.AddThemeFontSizeOverride("font_size", 14);
        _hint.AddThemeColorOverride("font_color", new Color(0.55f, 0.52f, 0.45f));
        _hint.HorizontalAlignment = HorizontalAlignment.Center;
        box.AddChild(_hint);

        Visible = false;
    }

    public void Show(string date, string intro, string note, Action onDone)
    {
        _date.Text = date;
        _text.Text = intro;
        _note.Text = note;
        _note.Visible = note != "";
        _onDone = onDone;
        _t = 0f;
        _armed = false;
        _dismissing = false;
        _fadeA = 0.94f;                                  // v4.07: 复位淡出残留
        var full = new Color(1, 1, 1, 1);
        _date.Modulate = full; _text.Modulate = full; _note.Modulate = full; _hint.Modulate = full;
        Visible = true;
    }

    public override void _Process(double delta)
    {
        if (!Visible) return;
        // v3.91：幕间黑屏淡出，而非瞬间消失——消除「回车一闪」（暗→亮硬切读成闪屏）。
        // v4.07：文字同步淡出——之前只淡 _bg 底色，labels 保持全不透明直到整层
        // Visible=false，末尾那一下「字突然消失」也是一次小闪。
        if (_dismissing)
        {
            _fadeA = Mathf.Max(0f, _fadeA - (float)delta * 3.4f); // ≈0.28s 淡出
            _bg.Color = new Color(0.055f, 0.05f, 0.045f, _fadeA);
            var la = Mathf.Clamp(_fadeA / 0.94f, 0f, 1f);
            _date.Modulate = new Color(1, 1, 1, la);
            _text.Modulate = new Color(1, 1, 1, la);
            _note.Modulate = new Color(1, 1, 1, la);
            _hint.Modulate = new Color(1, 1, 1, la);
            if (_fadeA <= 0.004f)
            {
                Visible = false;
                _onDone?.Invoke();
                _onDone = null;
            }
            return;
        }
        _t += (float)delta;
        if (!_armed && _t > 0.35f) _armed = true; // 防止同帧残留按键跳过
        if (_armed && Input.IsActionJustPressed("advance"))
        {
            _dismissing = true; // 改为淡出，不再瞬间消失
        }
    }
}
