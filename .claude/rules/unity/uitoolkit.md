---
paths:
  - "Assets/UI/**"
  - "**/*.uxml"
  - "**/*.uss"
  - "Assets/Scripts/Unity/UI/**"
---

# UI Toolkit Architecture

The project uses Unity UI Toolkit exclusively. Do not add Canvas, UGUI, or uGUI components.

## Layer Model

In practice, every UI surface in every scene (`GameHUD`, `GameMenuUI`, `SettingsWindowUI`, `MainMenuUI`, `LoadWindowUI`, `FlyTextUI`, etc.) shares a single `PanelSettings` asset:

```
Assets/UI/HUD/          → HUDPanelSettings.asset  — the only PanelSettings wired into any scene
Assets/UI/Overlay/      → OverlayPanelSettings.asset — exists on disk but unused; not referenced by any scene
```

There is no `ModalPanelSettings.asset`. Layering between surfaces sharing `HUDPanelSettings.asset` is controlled entirely via `PanelRenderer.sortingOrder` (`int`, inherited from `Renderer`) — higher values draw on top. Most existing surfaces use `sortingOrder: 0`. `FlyTextNotifierDocument._topMostSortingOrder` (default `1000`, serialized field) is applied in `Awake()` so the fly-text layer renders above everything else by default. Do not introduce fractional sorting orders; `PanelRenderer` cannot express them.

If a future UI surface needs to render above fly text, pick a `sortingOrder` higher than `1000` — don't rely on scene-authoring discretion.

## UXML Composition

Each layer's root UXML composes sub-panels via templates:

```xml
<ui:Template src="project://database/Assets/UI/HUD/CountryInfo/CountryInfo.uxml" name="CountryInfo" />
<ui:VisualElement name="hud-root">
    <ui:Instance template="CountryInfo" name="country-info" class="country-info-panel" />
</ui:VisualElement>
```

- Layout/position styles (bottom bar, absolute positioning) go in the **layer USS** targeting the instance class
- Typography and internal element styles go in the **template's own USS**
- Always use `<ui:Style>` with the `ui:` prefix — bare `<Style>` breaks UI Builder

## State Layer

- `VisualState` (from `GS.Main`) is a pure C# object injected via VContainer into binding MonoBehaviours
- State objects implement `INotifyPropertyChanged` — use `PropertyChanged` event (not custom `Action<T>`)
- Binding subscribes in `OnEnable`, unsubscribes in `OnDisable`, calls `Refresh` immediately on enable for sync

## Binding Structure

Split into two parts per layer:

**Binding MonoBehaviour** (e.g. `HUDDocument`) — one per `PanelRenderer`:
- Registers `PanelRenderer.RegisterUIReloadCallback` and queries named root elements from the callback's `VisualElement`, instantiates view objects
- Injects `VisualState` via `[Inject] void Construct(VisualState state)`
- Subscribes to state events and calls `view.Refresh(state.SubState)`

**View class** (e.g. `CountryInfoView`) — plain C#, not a MonoBehaviour:
- Constructor receives the root `VisualElement` (the template container), queries child elements
- Exposes a single `Refresh(SubState state)` method — no knowledge of events or injection
- Controls visibility via `_root.style.display`

```csharp
class CountryInfoView {
    readonly VisualElement _root;
    readonly Label _name;

    public CountryInfoView(VisualElement root) {
        _root = root;
        _name = root.Q<Label>("country-name");
    }

    public void Refresh(SelectedCountryState state) {
        _root.style.display = state.IsValid ? DisplayStyle.Flex : DisplayStyle.None;
        _name.text = state.CountryId ?? string.Empty;
    }
}
```


## More (load on demand)

Read `.claude/references/unity/uitoolkit.md` before implementing list animations, tabs/windows, shared USS catalogue, click-through, dynamic USS scope, Unity 6 USS/C# limitations, tooltips, chip grids, click-event bugs, SuppressRefresh, layout gotchas, or overlay slides. Those requirements are not optional.

To create extra PanelSettings, use the Unity CLI (`unity command`) on this checkout.
