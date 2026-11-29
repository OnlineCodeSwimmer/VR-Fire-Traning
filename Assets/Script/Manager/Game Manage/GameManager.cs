using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.XR;
using UnityEngine.XR.Interaction.Toolkit.Locomotion.Movement;

public class GameManager : MonoBehaviour
{
    [HideInInspector] public static GameManager instance;

    //Checking Varible
    [HideInInspector]public bool hasWetRag;
    [HideInInspector]public int wrongCount;

    //Player Body Component
    [Header("Player Body Component")]
    public Transform playerRoot; 
    public Transform playerHead;

    //Player Move
    [Header("Player Move Setting")]
    public GameObject move;
    public float sprayMoveMultiplier = 0.9f;
    public TeleportationActivator teleportationActivator;
    private ContinuousMoveProvider moveProvider;
    private float normalMoveSpeed;


    //Chanllenge Timer
    private float challengeStartedAt = -1f;


    //Bend Detection Varible
    private float standingHeight;
    private bool smokeBendCheckEnabled;
    private bool standingHeightReady;
    [HideInInspector]public float smokeStandingTime; 
    private float lastSmokeFixedTime = -1f;

    //SelectModeChecking
    [HideInInspector] public bool hasSelectedMode;

    //Pause Varible
    private bool movementAllowed;
    private bool trainingPaused;
    private float timeScaleBeforePause;


    public void Awake()
    {
        instance = this;
        SetPlayerMovementEnabled(false);
        moveProvider = move.GetComponent<ContinuousMoveProvider>();
        normalMoveSpeed = moveProvider.moveSpeed;
    }

    private void Start() 
    {
        StartCoroutine(RecordStandingHeight());
    }
    public bool HasWrongPlacement() 
    {
        return wrongCount > 0;
    }



    //Bend Detection Related
    private IEnumerator RecordStandingHeight()
    { 
        bool tracked = false;
        while (!tracked)
        {
            InputDevices.GetDeviceAtXRNode(XRNode.Head).TryGetFeatureValue(CommonUsages.isTracked, out tracked);
            yield return null;
        }

        standingHeight = playerRoot.InverseTransformPoint(playerHead.position).y; // 记录相对 Player 的高度。
        standingHeightReady = true;
    }


    public void CountStandingInSmoke() 
    {
        if (!smokeBendCheckEnabled || !standingHeightReady || lastSmokeFixedTime == Time.fixedTime) return;

        if (IsBendingDown()) return;

        lastSmokeFixedTime = Time.fixedTime;
        smokeStandingTime += Time.fixedDeltaTime;
    }

    public bool IsBendingDown()
    {
        if (!standingHeightReady) return false;

        float headHeight = playerRoot.InverseTransformPoint(playerHead.position).y;
        return headHeight <= standingHeight - 0.15f;
    }

    //Player Move Related
    public void SetPlayerMovementEnabled(bool canMove)
    {
        movementAllowed = canMove;
        ApplyPlayerMovement();
    }


    public void SetSprayResistance(bool isSpraying)
    {
        moveProvider.moveSpeed = isSpraying ? normalMoveSpeed * sprayMoveMultiplier : normalMoveSpeed;
    }

    public void StartSmokeBendCheck()
    {
        smokeBendCheckEnabled = true;
    }

    //Chanllenge Timer Relalted
    public void StartChallengeTimer() 
    {
        if (challengeStartedAt >= 0f) return;

        challengeStartedAt = Time.time;
    }

    public float GetChallengeElapsedTime() 
    {
        if (challengeStartedAt < 0f) return 0f;

        return Time.time - challengeStartedAt;
    }
    public bool IsChallengeOverTime() 
    {
        return GetChallengeElapsedTime() > 180f;
    }


    //Pause Related
    public void SetTrainingPaused(bool paused)
    {
        if (trainingPaused == paused) return;
        if (paused) timeScaleBeforePause = Time.timeScale;
        trainingPaused = paused;
        Time.timeScale = paused ? 0f : timeScaleBeforePause;
        AudioListener.pause = paused;
        ApplyPlayerMovement();
    }

    private void ApplyPlayerMovement()
    {
        bool canMove = movementAllowed && !trainingPaused;
        move.SetActive(canMove);
        teleportationActivator.allowTeleport = canMove;
        teleportationActivator.teleportInteractor.enabled = canMove;
    }



}

