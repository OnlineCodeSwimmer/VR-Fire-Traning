using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class TutorialModeButton : MonoBehaviour
{
    public GameObject modeSelectionPanel;
    public GameObject guidanceUI;

    public void StartTutorial() // 新增：绑定到 Tutorial 按钮的 On Click()。
    {
        modeSelectionPanel.SetActive(false);
        guidanceUI.SetActive(true);
        GameManager.instance.hasSelectedMode = true;
    }
}
