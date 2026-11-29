using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class ExtinguishableFire : MonoBehaviour
{
    public float secondsToExtinguish;

    //Recodr Fire Extinguish
    [HideInInspector] public bool isExtinguished;

    //Timer
    private float sprayTimer;
    private int lastHitFrame = -1;

    //Air Wall
    [HideInInspector] public GameObject airWallToDisable;



    private void OnEnable() 
    {
        ResetFire();
    }

    private void ResetFire() 
    {
        isExtinguished = false;
        sprayTimer = 0f;
        lastHitFrame = -1;
    }

    private void OnParticleCollision(GameObject other)
    {
        if (!other.CompareTag("ExtinguisherSpray")) return; 
        if (lastHitFrame == Time.frameCount) return; 

        lastHitFrame = Time.frameCount;
        sprayTimer += Time.deltaTime;

        if (sprayTimer >= secondsToExtinguish)
        {
            GetComponent<ParticleSystem>().Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear);
            isExtinguished = true;
            PoolManager.instance.Recycle(gameObject);
            if (airWallToDisable != null)
            {
                airWallToDisable.SetActive(false);
            }
        }
    }
}
