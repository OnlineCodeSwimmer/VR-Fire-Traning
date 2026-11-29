using System.Collections;
using System.Collections.Generic;
using TMPro;
using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Interactables;

public class GuideUI : MonoBehaviour
{
    //Condition Enum
    public enum AdvanceTrigger //Enum for step conditions
    {
        NextButton,
        AllContrabandCollected,
        ExtinguisherPickedUp,
        SafetyPinPulledOut,
        NozzlePickedUp,
        FireExtinguished,
        NoseCovered,
        BentDown,

    }


    //Guide Step Data
    [System.Serializable]
    public class GuideStep
    {
        public GameObject context;
        public Transform movePoint;
        public AdvanceTrigger advanceOn;
        public bool explodeOnNext;
        public bool lockMovement;
        public bool startBendCheckOnNext;
        public bool startTimerOnShow;
        public bool showInFrontOfPlayer;
        public bool facePlayer;
        public AudioClip voiceClip;
    }

    //Explosion Varible
    public DoorEffect doorEffect;

    //Step Varible
    public GuideStep[] steps;
    private int currentIndex;

    //Animation Varible
    public float moveDuration = 0.8f;

    //Moving Checking Varible
    private bool isMoving;

    //ContrabandCollected Finish Varible
    private bool allContrabandCollected;

    //UI Component
    public GameObject nextButton;
    public TMP_Text nextButtonText;

    //Face Player Component
    private UIFacePlayer uiFacePlayer;

    //Extinguisher 
    public XRGrabInteractable[] extinguishers = System.Array.Empty<XRGrabInteractable>();
    public SafetyPinReleaseEvent[] safetyPins = System.Array.Empty<SafetyPinReleaseEvent>();
    public XRGrabInteractable[] nozzles = System.Array.Empty<XRGrabInteractable>();

    //Audio Source Component
    private AudioSource voiceSource;

    private void Awake()
    {
        uiFacePlayer=GetComponent<UIFacePlayer>();
        voiceSource=GetComponent<AudioSource>();
    }

    private void OnEnable()
    {
        ResetGuide();
    }

    private void Update()
    {
        CheckGrabbed(AdvanceTrigger.ExtinguisherPickedUp, extinguishers); 
        CheckSafetyPinPulledOut();
        CheckGrabbed(AdvanceTrigger.NozzlePickedUp, nozzles);
        CheckFireExtinguished();
        CheckNoseCovered();
        CheckBendDown();
    }







    private void ResetGuide()
    {
        currentIndex = 0;
        isMoving = false;

        for (int i = 0; i < steps.Length; i++) //Iterate all steps, activate only the first step.
        {
            steps[i].context.SetActive(i == 0);
        }

        if (steps.Length > 0 && steps[0].movePoint != null)
        {
            transform.position = steps[0].movePoint.position;
        }

        nextButton.SetActive(steps.Length > 0 && steps[0].advanceOn == AdvanceTrigger.NextButton);
        if (nextButtonText != null) nextButtonText.text = currentIndex == steps.Length - 1 ? "Close" : "Continue";

        if (uiFacePlayer != null)
        {
            uiFacePlayer.enabled = steps.Length > 0 && steps[0].facePlayer;
        }

        if (steps.Length > 0)
        {
            GameManager.instance.SetPlayerMovementEnabled(!steps[0].lockMovement);
            AudioManager.instance.PlayVoice(voiceSource, steps[0].voiceClip);
        }

        TryAdvance(AdvanceTrigger.AllContrabandCollected); // Apply a check completed before the guide opened.
    }


    public void Next() 
    {
        TryAdvance(AdvanceTrigger.NextButton);
    }

    public void FinishContrabandCheck() 
    {
        allContrabandCollected = true;
        TryAdvance(AdvanceTrigger.AllContrabandCollected);
    }

    private void TryAdvance(AdvanceTrigger trigger)
    {
        if (!isActiveAndEnabled || steps.Length == 0) return;
        if (isMoving && (trigger != AdvanceTrigger.NextButton || currentIndex != steps.Length - 1)) return;
        if (steps[currentIndex].advanceOn != trigger) return;
        if (trigger == AdvanceTrigger.AllContrabandCollected && !allContrabandCollected) return;
        if (trigger == AdvanceTrigger.NextButton && steps[currentIndex].explodeOnNext) doorEffect.Blownaway();
        if (trigger == AdvanceTrigger.NextButton && steps[currentIndex].startBendCheckOnNext) GameManager.instance.StartSmokeBendCheck();



        //If it is already the last page, close the guide after execution.
        if (currentIndex + 1 >= steps.Length)
        {
            gameObject.SetActive(false);
            return;
        }

        steps[currentIndex].context.SetActive(false);
        currentIndex++;

        GuideStep step = steps[currentIndex];
        GameManager.instance.SetPlayerMovementEnabled(!step.lockMovement);
        if (step.startTimerOnShow) GameManager.instance.StartChallengeTimer();
        step.context.SetActive(true);
        AudioManager.instance.PlayVoice(voiceSource, step.voiceClip);
        nextButton.SetActive(step.advanceOn == AdvanceTrigger.NextButton);
        if (nextButtonText != null) nextButtonText.text = currentIndex == steps.Length - 1 ? "Close" : "Continue";

        //Moving
        Transform point = step.movePoint;
        if (step.showInFrontOfPlayer)
        {
            PlaceInFrontOfPlayer();
        }
        else if (point != null && (transform.position != point.position || Quaternion.Angle(transform.rotation, point.rotation) > 0.1f))
        {
            StartCoroutine(MoveTo(point.position, point.rotation));
            return;
        }

        if (uiFacePlayer != null) uiFacePlayer.enabled = step.facePlayer;

        TryAdvance(AdvanceTrigger.AllContrabandCollected); // Apply a check completed before reaching this step.
    }

    private IEnumerator MoveTo(Vector3 destination, Quaternion targetRotation)
    {
        //Keep the UI¡¯s automatic rotation toward the player disabled while the coroutine runs. Re-enable it when the coroutine finishes.
        if (uiFacePlayer != null) uiFacePlayer.enabled = false; 


        isMoving = true;
        Vector3 startPosition = transform.position;
        Quaternion startRotation = transform.rotation;

        for (float elapsed = 0f; elapsed < moveDuration; elapsed += Time.unscaledDeltaTime)
        {
            float progress = elapsed / moveDuration; 
            Vector3 position = Vector3.Lerp(startPosition, destination, progress);
            Quaternion rotation = Quaternion.Slerp(startRotation, targetRotation, progress); 
            transform.SetPositionAndRotation(position, rotation); 
            yield return null;
        }

        transform.SetPositionAndRotation(destination, targetRotation); 
        isMoving = false;
        TryAdvance(AdvanceTrigger.AllContrabandCollected); // Apply a check completed before the movement ended.
        if (uiFacePlayer != null) uiFacePlayer.enabled = steps[currentIndex].facePlayer;
    }


    private void PlaceInFrontOfPlayer()
    {
        Transform head = GameManager.instance.playerHead;
        Vector3 forward = Vector3.ProjectOnPlane(head.forward, Vector3.up);
        if (forward.sqrMagnitude < 0.0001f) forward = GameManager.instance.playerRoot.forward;

        transform.position = head.position + forward.normalized * 1.2f;
    }

    //Extinguisher Related
    private void CheckSafetyPinPulledOut() 
    {
        if (steps.Length == 0 || steps[currentIndex].advanceOn != AdvanceTrigger.SafetyPinPulledOut) return;

        foreach (SafetyPinReleaseEvent pin in safetyPins)
        {
            if (pin == null || !pin.IsPulledOut) continue;
            TryAdvance(AdvanceTrigger.SafetyPinPulledOut); 
            return;
        }
    }

    private void CheckGrabbed(AdvanceTrigger trigger, XRGrabInteractable[] targets) 
    {
        if (steps.Length == 0 || steps[currentIndex].advanceOn != trigger) return;

        foreach (XRGrabInteractable target in targets)
        {
            if (target == null || !target.isSelected) continue;
            TryAdvance(trigger); 
            return;
        }
    }

    private void CheckFireExtinguished() 
    {
        if (doorEffect == null || doorEffect.corridorFire == null || !doorEffect.corridorFire.isExtinguished) return;
        TryAdvance(AdvanceTrigger.FireExtinguished);
    }

    private void CheckNoseCovered() 
    {
        if (GameManager.instance == null || !GameManager.instance.hasWetRag) return;
        TryAdvance(AdvanceTrigger.NoseCovered);
    }

    private void CheckBendDown()
    {
        if (GameManager.instance == null || !GameManager.instance.IsBendingDown()) return;

        TryAdvance(AdvanceTrigger.BentDown);
    }


}
