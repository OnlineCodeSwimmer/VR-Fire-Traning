using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.SceneManagement;

public class PauseMenu : MonoBehaviour
{
    //Input Related
    [Header("Input Setting")]
    public InputActionReference toggleAction;

    //UI Component
    [Header("UI Component")]
    public GameObject pauseMenu;
    public GameObject settingsPage; 
    public CanvasGroup[] trainingUI;

    private void OnEnable()
    {
        toggleAction.action.performed += OpenMenu;
    }

    private void OnDisable()
    {
        toggleAction.action.performed -= OpenMenu;
    }

    private void OpenMenu(InputAction.CallbackContext context)
    {
        if (!GameManager.instance.hasSelectedMode || pauseMenu.activeSelf || settingsPage.activeSelf) return;

        GameManager.instance.SetTrainingPaused(true);
        PlaceInFrontOfPlayer();
        SetTrainingUIVisible(false);
        pauseMenu.SetActive(true);
    }

    public void Resume()
    {
        GameManager.instance.SetTrainingPaused(false);
        pauseMenu.SetActive(false);
        SetTrainingUIVisible(true);
    }


    public void OpenMainMenu()
    {
        GameManager.instance.SetTrainingPaused(false);
        SceneManager.LoadScene(SceneManager.GetActiveScene().buildIndex);
    }

    private void SetTrainingUIVisible(bool visible)
    {
        foreach (CanvasGroup group in trainingUI)
        {
            group.alpha = visible ? 1f : 0f;
            group.interactable = visible;
            group.blocksRaycasts = visible;
        }
    }

    private void PlaceInFrontOfPlayer()
    {
        Transform head = GameManager.instance.playerHead;
        Vector3 forward = Vector3.ProjectOnPlane(head.forward, Vector3.up);
        if (forward.sqrMagnitude < 0.0001f) forward = GameManager.instance.playerRoot.forward;

        forward.Normalize();
        pauseMenu.transform.SetPositionAndRotation(head.position + forward * 1.2f, Quaternion.LookRotation(forward, Vector3.up));
    }
}
