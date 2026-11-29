using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class Settings : MonoBehaviour
{
    private GameObject previousPage;

    public void OpenFrom(GameObject page)
    {
        previousPage = page;
        transform.SetPositionAndRotation(page.transform.position, page.transform.rotation);
        page.SetActive(false);
        gameObject.SetActive(true);
    }

    public void Back()
    {
        gameObject.SetActive(false);
        previousPage.SetActive(true);
    }
}
