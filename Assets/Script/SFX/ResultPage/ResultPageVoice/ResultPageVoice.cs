using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class ResultPageVoice : MonoBehaviour
{
    public AudioClip voiceClip;

    private void OnEnable()
    {
        PlayPageVoice();
    }

    private void PlayPageVoice()
    {
        AudioManager.instance.PlayVoice(GetComponent<AudioSource>(), voiceClip);
    }
}
