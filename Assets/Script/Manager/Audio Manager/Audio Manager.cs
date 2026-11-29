using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Audio;

public class AudioManager : MonoBehaviour
{  
    [HideInInspector] public static AudioManager instance;

    public AudioMixer audioMixer;

    public void Awake()
    {
        instance = this;
    }

    public void PlaySFX(AudioSource source)
    {
        PlaySFX(source, source.clip); 
    }

    
    public void PlaySFX(AudioSource source, AudioClip clip)
    {
        source.PlayOneShot(clip);
    }

    public void PlayLoopSound(AudioSource source) 
    {
        source.Play();
    }

    public void StopLoopSound(AudioSource source)
    {
        source.Stop();
    }


    public void PlayVoice(AudioSource source, AudioClip clip)
    {
        source.Stop();
        source.clip = clip;
        source.Play();
    }


    //Setting Audio Volume Related
    public void SetMasterVolume(float volume)
    {
        SetMixerVolume("MasterVolume", volume);
    }

    public void SetSfxVolume(float volume)
    {
        SetMixerVolume("SfxVolume", volume);
    }

    public void SetNarrationVolume(float volume)
    {
        SetMixerVolume("NarrationVolume", volume);
    }

    // 新增：把滑条的 0–1 转成 Mixer 的分贝值。
    private void SetMixerVolume(string parameter, float volume)
    {
        float decibels = 20f * Mathf.Log10(Mathf.Max(volume, 0.0001f));
        audioMixer.SetFloat(parameter, decibels);
    }
}
