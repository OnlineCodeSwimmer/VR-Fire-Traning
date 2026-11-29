using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Interactables; 
using UnityEngine.XR.Interaction.Toolkit.Interactors;

public class ExtinguisherSpray : MonoBehaviour
{
    [SerializeField] private SafetyPinReleaseEvent safetyPin;
    [SerializeField] private ParticleSystem sprayVFX;

    //SFX
    public AudioSource spraySource;

    //XR Grab Component
    public XRGrabInteractable nozzleGrab;

    //Checking Varible
    private bool sprayStarted;



    private void OnDisable()
    {
        StopSpray();
    }

    public void TrySpray() //Activated  Event
    {
        if (sprayStarted || !safetyPin.IsPulledOut || !nozzleGrab.isSelected) return;
        sprayVFX.Play();

        sprayStarted = true;
        GameManager.instance.SetSprayResistance(true);

        //Trigger vibration when spraying starts
        InvokeRepeating("PlaySprayVibration", 0f, 0.1f);

        AudioManager.instance.PlayLoopSound(spraySource);
    }

    public void StopSpray()
    {
        if (!sprayStarted) return;
        sprayStarted = false;
        CancelInvoke("PlaySprayVibration");
        sprayVFX.Stop();
        GameManager.instance.SetSprayResistance(false);
        AudioManager.instance.StopLoopSound(spraySource);
    }


    public bool IsSpraying()
    {
        return sprayVFX != null && sprayVFX.isEmitting;
    }

    private void PlaySprayVibration()
    {
        if (nozzleGrab.firstInteractorSelecting is XRBaseInputInteractor hand)
        {
            hand.SendHapticImpulse(0.12f, 0.1f);
        }
    }

    public void OnNozzleReleased()//Select Exit Event
    {
        if (sprayStarted)
        {
            StopSpray();

        }
    }
}
