using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class DoorEffect : MonoBehaviour
{
    //Explosion Physics Setting
    [Header("Explosion Physics Setting")]
     public ParticleSystem explosion;
     public float pushSpeed;
     public float tipSpeed;

    //Floor And Mesh
    [Header("Floor and Mesh")]
    public Collider floor;
    //Fire Effect   
    [Header("Fire Effect")]
    public ParticleSystem doorFireEffect;
    public GameObject roomFireTarget;
    [HideInInspector] public ExtinguishableFire corridorFire;

    //Fire and Explosion Checking
    private bool exploded;
    private bool burning;

    //SFX
    [Header("SFX")]
    public AudioSource explosionSource;
    public AudioSource roomFireSource;


    //Air Wall
    [Header("Air Wall")]
    public GameObject point2AirWall;

    //Explosion Effect
    [ContextMenu("Test Explosion")]
    public void Blownaway()
    {
        exploded = true;

        Rigidbody body = GetComponent<Rigidbody>();

        explosion.Play(true);
        //SFX
        AudioManager.instance.PlaySFX(explosionSource);

        roomFireTarget.SetActive(true);
        
        //SFX
        AudioManager.instance.PlayLoopSound(roomFireSource);

        body.position += Vector3.right * 0.25f;
        body.isKinematic = false;
        body.AddForce(Vector3.right*pushSpeed, ForceMode.VelocityChange); 
        body.angularVelocity = Vector3.back * tipSpeed; 
    }


    //Fire Effect
    private void OnCollisionStay(Collision collision)
    {
        if (!exploded || burning || collision.collider != floor) return;
        if (Mathf.Abs(Vector3.Dot(transform.up, Vector3.up)) > 0.25f) return; 

        burning = true;
        StartCoroutine(BurnThenFade());
    }

    private IEnumerator BurnThenFade()
    {
        Bounds bounds = GetComponent<MeshCollider>().bounds; 
        Vector3 position = new Vector3(bounds.center.x, bounds.max.y, bounds.center.z);

        GameObject fireObject = PoolManager.instance.Get(doorFireEffect.gameObject);
        fireObject.transform.SetParent(null); 
        fireObject.transform.SetPositionAndRotation(position, doorFireEffect.transform.rotation);
        corridorFire = fireObject.GetComponent<ExtinguishableFire>(); 
        corridorFire.airWallToDisable = point2AirWall; 
         fireObject.GetComponent<ParticleSystem>().Play(true); 
        yield return new WaitForSeconds(3f); 

        MeshRenderer[] parts = GetComponentsInChildren<MeshRenderer>();
        MaterialPropertyBlock block = new MaterialPropertyBlock();
        const float fadeDuration = 3f;

        for (float elapsed = 0f; elapsed < fadeDuration; elapsed += Time.deltaTime)
        {
            foreach (MeshRenderer part in parts)
            {
                Color color = part.sharedMaterial.color;
                color.a = 1f - elapsed / fadeDuration;
                part.GetPropertyBlock(block);
                block.SetColor("_BaseColor", color);
                part.SetPropertyBlock(block);
            }

            yield return null;
        }

        gameObject.SetActive(false); 
    }

}
