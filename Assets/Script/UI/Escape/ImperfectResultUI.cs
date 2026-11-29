using System.Collections;
using System.Collections.Generic;
using TMPro;
using UnityEngine;

public class ImperfectResultUI : MonoBehaviour
{
    //Some Context page
    [Header("Context pages")]
    public GameObject introPage;
    public GameObject noMaskPage;
    public GameObject wrongItemPage;
    public GameObject stoodInSmokePage;
    public GameObject overTimePage;

    //Component
    [Header("Some Component")]
    public TMP_Text buttonText;
    public TryAgainButton restartButton;

    //Page Manager
    private Queue<GameObject> pendingPages = new Queue<GameObject>();
    private GameObject currentPage;

    public bool ShowIfNeeded()
    {
        pendingPages.Clear();
        if (!GameManager.instance.hasWetRag) pendingPages.Enqueue(noMaskPage); 
        if (GameManager.instance.HasWrongPlacement()) pendingPages.Enqueue(wrongItemPage);
        if (GameManager.instance.smokeStandingTime > 10f) pendingPages.Enqueue(stoodInSmokePage);
        if (GameManager.instance.IsChallengeOverTime()) pendingPages.Enqueue(overTimePage);
        if (pendingPages.Count == 0) return false;

        currentPage = introPage;
        currentPage.SetActive(true);
        buttonText.text = "Next";
        gameObject.SetActive(true);
        return true;
    }


    public void Next()
    {
        if (pendingPages.Count == 0)
        {
            restartButton.TryAgain(); 
            return;
        }

        currentPage.SetActive(false);
        currentPage = pendingPages.Dequeue();
        currentPage.SetActive(true);
        if (pendingPages.Count == 0) buttonText.text = "Main Menu";
    }
}
