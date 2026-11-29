using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class ChallengeModeButton : MonoBehaviour
{
    public GameObject modeSelectionPanel;
    public GameObject challengeUI;

    public void StartChallenge()
    {
        modeSelectionPanel.SetActive(false);
        challengeUI.SetActive(true);
        GameManager.instance.hasSelectedMode = true;
    }
}
